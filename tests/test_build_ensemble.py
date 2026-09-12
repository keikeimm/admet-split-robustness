"""Correctness of the post-hoc ensemble analysis (experiments/build_ensemble.py).

The ensemble is built from committed raw predictions, not retrained, so the
correctness-critical part to test on synthetic data is ``summarise``: does it
rank the ensemble against single models correctly (1 = flattest slope), and
does it restrict each axis's rows to that axis's own methods?
"""

from __future__ import annotations

import pandas as pd
import pytest

from experiments.build_ensemble import ENSEMBLE_NAME, summarise
from tests.conftest import PROCESSED

METHODS = [
    "random", "cluster_0.8", "cluster_0.6", "cluster_0.4",
    "property_0.6", "property_0.4", "property_0.25",
    "chemspace_0.6", "chemspace_0.4", "chemspace_0.25",
]
DIFF = {
    "random": 0.30, "cluster_0.8": 0.40, "cluster_0.6": 0.60, "cluster_0.4": 0.70,
    "property_0.6": 0.42, "property_0.4": 0.55, "property_0.25": 0.68,
    "chemspace_0.6": 0.43, "chemspace_0.4": 0.56, "chemspace_0.25": 0.69,
}


def _frame(score_fn, models, endpoint="EP", seeds=range(5)):
    rows = []
    for model in models:
        for method in METHODS:
            for seed in seeds:
                rows.append(
                    {
                        "endpoint": endpoint,
                        "method": method,
                        "model": model,
                        "seed": seed,
                        "primary_score": score_fn(model, method, seed),
                        "difficulty": DIFF[method] + 0.001 * seed,
                    }
                )
    return pd.DataFrame(rows)


def test_summarise_ranks_ensemble_among_single_models():
    """A model set with one clearly flat model, one clearly steep model, and
    an ensemble score in between must rank the ensemble in the middle."""

    def score(mdl, me, s):
        d = DIFF[me]
        slope = {"flat": -0.01, "steep": -1.0, ENSEMBLE_NAME: -0.5}[mdl]
        return 1.0 - abs(slope) * d if slope < 0 else 1.0 + slope * d

    all_metrics = _frame(score, models=("flat", "steep"))
    ensemble = _frame(score, models=(ENSEMBLE_NAME,))

    out = summarise(ensemble, all_metrics)
    overall = out[out.axis == "overall"].set_index("model")
    assert overall.loc["flat", "slope"] > overall.loc[ENSEMBLE_NAME, "slope"] > overall.loc["steep", "slope"]
    assert overall.loc["flat", "robustness_rank"] == 1
    assert overall.loc[ENSEMBLE_NAME, "robustness_rank"] == 2
    assert overall.loc["steep", "robustness_rank"] == 3


def test_summarise_restricts_each_axis_to_its_own_methods():
    """A model that only degrades on the property axis (flat elsewhere) must
    show that asymmetry in the per-axis rows, not get averaged away."""

    def score(mdl, me, s):
        d = DIFF[me]
        if me.startswith("property"):
            return 1.0 - 1.0 * d
        return 1.0 - 0.01 * d  # ~flat: random, structural, chemspace

    all_metrics = _frame(score, models=("sensitive",))
    ensemble = _frame(lambda mdl, me, s: 1.0 - 0.01 * DIFF[me], models=(ENSEMBLE_NAME,))

    out = summarise(ensemble, all_metrics)
    sub = out[out.model == "sensitive"].set_index("axis")
    assert abs(sub.loc["structural", "slope"]) < 0.1
    assert abs(sub.loc["chemspace", "slope"]) < 0.1
    assert sub.loc["property", "slope"] < -0.7


def test_summarise_pools_endpoints_independently():
    def score(mdl, me, s):
        return 1.0 - 0.5 * DIFF[me]

    all_metrics = pd.concat(
        [_frame(score, models=("m",), endpoint=ep) for ep in ("EP1", "EP2")],
        ignore_index=True,
    )
    ensemble = pd.concat(
        [_frame(score, models=(ENSEMBLE_NAME,), endpoint=ep) for ep in ("EP1", "EP2")],
        ignore_index=True,
    )
    out = summarise(ensemble, all_metrics)
    assert set(out["endpoint"]) == {"EP1", "EP2"}
    for ep in ("EP1", "EP2"):
        sub = out[(out.endpoint == ep) & (out.axis == "overall")]
        assert set(sub["model"]) == {"m", ENSEMBLE_NAME}


# --------------------------------------------------------------------------- #
# checks against the real committed ensemble output
# --------------------------------------------------------------------------- #
@pytest.mark.slow
def test_real_ensemble_summary_is_complete():
    """If `python -m experiments.build_ensemble` has been run, its committed
    output must cover every endpoint with no missing/NaN robustness slopes."""
    path = PROCESSED.parents[1] / "results" / "analysis" / "ensemble_summary.csv"
    if not path.exists():
        pytest.skip(f"{path} not present (run `python -m experiments.build_ensemble`)")

    from src.data_loading import ENDPOINTS

    df = pd.read_csv(path)
    ens = df[df.model == ENSEMBLE_NAME]
    assert set(ens["endpoint"]) == set(ENDPOINTS)
    assert set(ens["axis"]) == {"overall", "structural", "property", "chemspace"}
    assert ens["slope"].notna().all()
    assert ens["robustness_rank"].between(1, ens["n_models"]).all()
    # never last on the pooled ("overall") slope, matching the paper's claim
    overall = ens[ens.axis == "overall"]
    assert (overall["robustness_rank"] < overall["n_models"]).all()
