"""Analysis correctness.

The analysis step turns raw scores into the paper's headline claim, so a sign or
aggregation bug here is exactly the "the experiment was wrong" failure mode. These
tests drive the functions with hand-built frames whose answers are known.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src import analysis as an

METHODS = [
    "random", "cluster_0.8", "scaffold", "cluster_0.6", "cluster_0.4",
    "property_0.6", "property_0.4", "property_0.25",
    "chemspace_0.6", "chemspace_0.4", "chemspace_0.25",
]
DIFF = {
    "random": 0.30, "cluster_0.8": 0.40, "scaffold": 0.50, "cluster_0.6": 0.60, "cluster_0.4": 0.70,
    # matched rungs, mirroring MATCHED_RUNGS: (cluster_0.8, property_0.6, chemspace_0.6), etc.
    "property_0.6": 0.42, "property_0.4": 0.55, "property_0.25": 0.68,
    "chemspace_0.6": 0.43, "chemspace_0.4": 0.56, "chemspace_0.25": 0.69,
}


def _frame(score_fn, models=("A", "B", "C"), seeds=range(5)):
    """Build a merged-style frame; score_fn(model, method, seed) -> primary_score."""
    rows = []
    for model in models:
        for method in METHODS:
            for seed in seeds:
                rows.append(
                    {
                        "endpoint": "EP",
                        "method": method,
                        "model": model,
                        "seed": seed,
                        "primary_metric": "spearman",
                        "primary_score": score_fn(model, method, seed),
                        "difficulty": DIFF[method] + 0.001 * seed,
                    }
                )
    return pd.DataFrame(rows)


def test_rankings_rank1_is_best():
    # A always best, then B, then C
    m = _frame(lambda mdl, me, s: {"A": 0.9, "B": 0.6, "C": 0.3}[mdl])
    r = an.rankings_table(m)
    top = r[r["rank"] == 1]
    assert set(top["model"]) == {"A"}
    assert set(r[r.model == "C"]["rank"]) == {3}


def test_rank_correlation_identical_and_reversed():
    same = _frame(lambda mdl, me, s: {"A": 0.9, "B": 0.6, "C": 0.3}[mdl])
    rc = an.rank_correlation(same)
    vs_scaf = rc[(rc.method_b == "scaffold") & (rc.method_a != "scaffold")]
    assert (vs_scaf["spearman"] == 1.0).all()  # ordering never changes

    # ordering fully reverses on the hardest split
    def rev(mdl, me, s):
        base = {"A": 0.9, "B": 0.6, "C": 0.3}
        flip = {"A": 0.3, "B": 0.6, "C": 0.9}
        return (flip if me == "cluster_0.4" else base)[mdl]

    rc2 = an.rank_correlation(_frame(rev))
    row = rc2[(rc2.method_a == "cluster_0.4") & (rc2.method_b == "scaffold")].iloc[0]
    assert row["spearman"] == pytest.approx(-1.0)
    assert row["ci_high"] <= 0  # CI reflects the reversal


def test_robustness_slope_sign_and_flatness():
    rng = np.random.default_rng(0)

    def score(mdl, me, s):
        d = DIFF[me]
        if mdl == "flat":
            return 0.5 + rng.normal(scale=0.002)
        if mdl == "declines":
            return 0.9 - 1.0 * d + rng.normal(scale=0.002)
        return 0.7 - 0.3 * d + rng.normal(scale=0.002)

    slopes = an.robustness_slopes(_frame(score, models=("flat", "declines", "mid")))
    by = slopes.set_index("model")
    assert abs(by.loc["flat", "slope"]) < 0.05
    assert by.loc["declines", "slope"] < -0.7
    assert by.loc["declines", "slope_ci_high"] < 0
    # flattest model ranks most robust
    assert by.loc["flat", "robustness_rank"] == 1


def test_axis_robustness_slopes_isolates_each_axis():
    """A model that only degrades along the property axis (flat on the
    structural sweep) must show that asymmetry in axis_robustness_slopes, not
    get averaged away as it would in the pooled robustness_slopes."""

    def score(mdl, me, s):
        d = DIFF[me]
        if me.startswith("property"):
            return 0.8 - 1.0 * d
        return 0.8 - 0.01 * d  # ~flat: random and the structural sweep

    out = an.axis_robustness_slopes(_frame(score, models=("sensitive",)))
    struct = out[(out.model == "sensitive") & (out.axis == "structural")].iloc[0]
    prop = out[(out.model == "sensitive") & (out.axis == "property")].iloc[0]
    chem = out[(out.model == "sensitive") & (out.axis == "chemspace")].iloc[0]

    assert abs(struct.slope) < 0.1
    assert abs(chem.slope) < 0.1  # chemspace axis untouched by `score` -> also flat
    assert prop.slope < -0.7
    assert struct.slope_diff_structural_minus_property == pytest.approx(struct.slope - prop.slope)
    assert struct.slope_diff_structural_minus_property > 0.5


def test_axis_matched_comparison_detects_systematic_offset():
    """If a model scores a fixed amount higher on the property split than on
    the structural split at every matched-difficulty rung, the comparison must
    report that offset (roughly, since the two axes' difficulty is only
    approximately matched) and flag it as significant."""

    def score(mdl, me, s):
        base = 0.8 - 0.5 * DIFF[me]
        return base + 0.10 if me.startswith("property") else base

    out = an.axis_matched_comparison(_frame(score, models=("only",)))
    sub = out[out.model == "only"]

    assert len(sub) == 3  # mild / medium / hard
    assert (sub["diff_structural_minus_property"] < -0.05).all()
    assert sub["significant"].all()  # true if *any* of the 3 pairwise contrasts is significant
    assert sub["significant_structural_minus_property"].all()
    assert sub["significant_property_minus_chemspace"].all()


def test_pairwise_dominance_probability_and_flip():
    def score(mdl, me, s):
        # A beats B everywhere; on cluster_0.4 that reverses
        if me == "cluster_0.4":
            return {"A": 0.2, "B": 0.8, "C": 0.5}[mdl]
        return {"A": 0.8, "B": 0.2, "C": 0.5}[mdl]

    dom = an.pairwise_dominance(_frame(score))
    ab = dom[(dom.model_a == "A") & (dom.model_b == "B")].set_index("method")
    assert ab.loc["scaffold", "p_a_beats_b"] == 1.0
    assert ab.loc["cluster_0.4", "p_a_beats_b"] == 0.0
    assert bool(ab.loc["cluster_0.4", "flips_vs_scaffold"]) is True
    assert bool(ab.loc["random", "flips_vs_scaffold"]) is False


def test_load_merged_flags_missing_difficulty(monkeypatch, tmp_path):
    metrics = pd.DataFrame(
        {
            "endpoint": ["EP"], "method": ["weird_split"], "model": ["A"], "seed": [0],
            "primary_metric": ["spearman"], "primary_score": [0.5],
        }
    )
    (tmp_path / "m.csv").write_text(metrics.to_csv(index=False))
    monkeypatch.setattr(an, "RAW_METRICS", tmp_path / "m.csv")
    monkeypatch.setattr(an, "ENDPOINTS", {})  # -> empty difficulty frame
    with pytest.raises((RuntimeError, ValueError)):
        an.load_merged()


def test_axis_comparison_labels_each_panel_with_its_own_metric(monkeypatch):
    seen = {}

    def capture(fig, stem, **_):
        seen.update({ax.get_title(): ax.get_ylabel() for ax in fig.axes})
        an.plt.close(fig)

    monkeypatch.setattr(an, "_save_figure", capture)
    an.figure_axis_comparison(pd.read_csv(an.ANALYSIS_DIR / "axis_matched_comparison.csv"))
    assert seen == {ep: f"test {spec.metric}" for ep, spec in an.ENDPOINTS.items()}


@pytest.mark.slow
def test_full_analysis_pipeline_on_real_results(tmp_path, monkeypatch):
    """Integration: run analysis.main() on the real grid output and check the
    artefacts are produced and internally consistent."""
    if not an.RAW_METRICS.exists():
        pytest.skip("grid not run; `python -m src.evaluate` first")
    monkeypatch.setattr(an, "ANALYSIS_DIR", tmp_path / "analysis")
    monkeypatch.setattr(an, "FIG_DIR", tmp_path / "figures")

    an.main()

    ranks = pd.read_csv(tmp_path / "analysis" / "rankings.csv")
    assert set(ranks["endpoint"]) == set(an.ENDPOINTS)
    # within every (endpoint, method) block, rank 1 is the top mean score
    for _, g in ranks.groupby(["endpoint", "method"]):
        assert g["rank"].min() == 1 and g["rank"].max() <= len(g)
        assert g.loc[g["rank"].idxmin(), "mean_score"] == g["mean_score"].max()
    for stem in (
        "axis_diagram", "degradation",
        "ranking_stability_1", "ranking_stability_2",
        "axis_comparison_1", "axis_comparison_2",
    ):
        for ext in ("pdf", "png"):
            assert (tmp_path / "figures" / f"{stem}.{ext}").stat().st_size > 5000

    axis_slopes = pd.read_csv(tmp_path / "analysis" / "axis_robustness_slopes.csv")
    assert set(axis_slopes["axis"]) == {"structural", "property", "chemspace"}
    axis_cmp = pd.read_csv(tmp_path / "analysis" / "axis_matched_comparison.csv")
    assert set(axis_cmp["rung"]) == {"mild", "medium", "hard"}
    for a, b in [("structural", "property"), ("structural", "chemspace"), ("property", "chemspace")]:
        assert axis_cmp[f"diff_{a}_minus_{b}_ci_low"].le(axis_cmp[f"diff_{a}_minus_{b}_ci_high"]).all()

    pat = pd.read_csv(tmp_path / "analysis" / "endpoint_pattern.csv")
    assert set(pat["endpoint"]) == set(an.ENDPOINTS)
    assert pat["n_distinct_rank1_models"].ge(1).all()
    assert set(pat["task"]) <= {"classification", "regression"}

    inter = pd.read_csv(tmp_path / "analysis" / "axis_interaction_test.csv")
    assert set(inter["scope"]) == {"endpoint", "pooled"}
    omni = inter[inter["row_type"] == "omnibus"]
    conv = omni[omni["converged"]]
    assert conv["p"].notna().all() and conv["p"].between(0, 1).all()
    assert (conv["lrt_df"] == 2).all()  # 3 axes -> 2 interaction dummies
    # FDR-adjusted p-values are only computed for the 8 per-endpoint omnibus tests
    ep_rows = omni[omni["scope"] == "endpoint"]
    assert ep_rows["p_fdr_bh"].notna().all()
    assert ep_rows["p_fdr_bh"].between(0, 1).all()
    assert (ep_rows["p_fdr_bh"] >= ep_rows["p"]).all()  # BH never sharpens a p-value
    assert omni.loc[omni["scope"] == "pooled", "p_fdr_bh"].isna().all()
    # descriptive per-contrast coefficients are still reported, but not FDR-corrected
    coefs = inter[inter["row_type"] == "coefficient"]
    assert set(coefs["term"]) == {
        "difficulty_c:axis[T.structural]", "difficulty_c:axis[T.chemspace]",
    }
    assert coefs["p_fdr_bh"].isna().all()


def test_axis_interaction_test_recovers_a_known_interaction():
    """A model set that degrades steeply on the structural axis but is flat on
    the property and chemspace axes must produce a significant omnibus
    difficulty x axis test, and a negative, significant structural-vs-property
    coefficient (slope more negative on the structural axis)."""
    rng = np.random.default_rng(0)

    def score(mdl, me, s):
        d = DIFF[me]
        k = 1.5 if me.startswith("cluster") else 0.2
        return 1.0 - k * d + rng.normal(scale=0.01)

    m = _frame(score, models=tuple("ABCDEFGH"))
    out = an.axis_interaction_test(m)

    omni = out[(out.scope == "endpoint") & (out.row_type == "omnibus")].iloc[0]
    # `converged` is the optimizer's own (sometimes overly conservative) self
    # report; the LRT is accepted whenever both nested fits give a finite
    # log-likelihood, so check that directly rather than requiring `converged`.
    assert pd.notna(omni["p"])
    assert omni["lrt_df"] == 2  # 3 axes -> 2 interaction dummies
    assert bool(omni["significant"])
    assert bool(omni["significant_fdr_bh"])  # single true positive survives FDR

    coef = out[
        (out.scope == "endpoint") & (out.row_type == "coefficient")
        & (out.term == "difficulty_c:axis[T.structural]")
    ].iloc[0]
    assert coef["coef"] < 0
    assert bool(coef["significant"])


def test_axis_interaction_fdr_correction_flags_only_the_real_effects():
    """With several endpoints, a mix of one clear structural-axis effect and
    several pure-noise ones, BH correction on the omnibus test must keep the
    real effect and not inflate the noise endpoints to significance."""
    rng = np.random.default_rng(1)

    def make_score(strength):
        def score(mdl, me, s):
            d = DIFF[me]
            k = strength if me.startswith("cluster") else 0.2 * strength / 1.5
            return 1.0 - (k if strength else 0.5) * d + rng.normal(scale=0.01)
        return score

    frames = []
    for ep, strength in [("real", 1.5), ("noise1", 0.0), ("noise2", 0.0), ("noise3", 0.0)]:
        f = _frame(make_score(strength), models=tuple("ABCDEFGH"))
        f["endpoint"] = ep
        frames.append(f)
    m = pd.concat(frames, ignore_index=True)

    out = an.axis_interaction_test(m)
    ep_rows = out[(out.scope == "endpoint") & (out.row_type == "omnibus")]
    assert bool(ep_rows.set_index("endpoint").loc["real", "significant_fdr_bh"])
    assert ep_rows["p_fdr_bh"].notna().all()


def test_axis_interaction_frame_drops_random_and_labels_axes():
    m = _frame(lambda mdl, me, s: 0.5)
    d = an._interaction_frame(m)
    assert "random" not in set(d["method"]) and "scaffold" not in set(d["method"])
    assert set(d["axis"]) == {"structural", "property", "chemspace"}
    assert d.loc[d.method.str.startswith("cluster"), "axis"].eq("structural").all()
    assert d.loc[d.method.str.startswith("chemspace"), "axis"].eq("chemspace").all()
