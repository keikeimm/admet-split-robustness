"""End-to-end pipeline correctness on a synthetic endpoint.

These are the tests that guard against "the experiment silently computed the
wrong thing": test/train leakage, feature-row misalignment, scoring the wrong
rows, or a prediction/label mix-up in the recorded results.
"""

from __future__ import annotations

import json

import numpy as np
import pytest

import src.evaluate as ev
from src.models import MODEL_NAMES


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    """A synthetic classification endpoint wired into src.evaluate."""
    rng = np.random.default_rng(0)
    n, d = 600, 16
    x_fp = rng.normal(size=(n, d)).astype(np.float32)
    x_emb = rng.normal(size=(n, 8)).astype(np.float32)
    w = rng.normal(size=d)
    y = (x_fp @ w > 0).astype(float)

    endpoint = "BBB_Martins"  # a real classification key in ENDPOINTS

    perm = rng.permutation(n)
    split = {
        "train": sorted(perm[:360].tolist()),
        "valid": sorted(perm[360:480].tolist()),
        "test": sorted(perm[480:].tolist()),
        "n_train": 360, "n_valid": 120, "n_test": 120, "n_total": n,
    }
    split_dir = tmp_path / endpoint / "splits"
    split_dir.mkdir(parents=True)
    (split_dir / "random__seed0.json").write_text(json.dumps(split))

    monkeypatch.setattr(ev, "SPLIT_DIR", tmp_path)
    monkeypatch.setattr(ev, "RAW_METRICS", tmp_path / "raw_metrics")
    (tmp_path / "raw_metrics").mkdir()

    features = {"fingerprint_descriptors": x_fp, "chemberta": x_emb}
    return {"endpoint": endpoint, "y": y, "features": features, "split": split, "x_fp": x_fp}


def test_scores_exactly_the_split_test_rows_with_matching_labels(workspace):
    r = ev.run_cell(
        workspace["endpoint"], "random", 0, "catboost",
        features=workspace["features"], y=workspace["y"],
    )
    assert r["test_indices"] == workspace["split"]["test"]
    assert r["y_true"] == [float(v) for v in workspace["y"][workspace["split"]["test"]]]
    assert len(r["y_pred"]) == len(workspace["split"]["test"])
    assert r["n_train"] == 360 and r["n_test"] == 120
    assert 0.0 <= r["primary_score"] <= 1.0


def test_pipeline_learns_real_signal(workspace):
    r = ev.run_cell(
        workspace["endpoint"], "random", 0, "xgboost",
        features=workspace["features"], y=workspace["y"],
    )
    assert r["primary_score"] > 0.75  # positive control: signal is learnable


@pytest.mark.parametrize("model", list(MODEL_NAMES))
def test_no_leakage_random_labels_score_near_chance(workspace, model):
    """If y is pure noise, a leak-free pipeline cannot beat chance on the test
    set for *any* model. A leak (test rows in training, or a favourable
    y_true/y_pred misalignment) would push ROC-AUC well above 0.5."""
    rng = np.random.default_rng(123)
    y_noise = rng.integers(0, 2, size=len(workspace["y"])).astype(float)
    r = ev.run_cell(
        workspace["endpoint"], "random", 0, model,
        features=workspace["features"], y=y_noise,
    )
    assert 0.28 < r["primary_score"] < 0.72


@pytest.mark.parametrize("method", ["random", "scaffold", "cluster_0.4", "property_0.25", "chemspace_0.25"])
def test_run_cell_scores_the_split_file_test_set_for_any_method(workspace, tmp_path, method):
    """Every split method feeds run_cell the exact test indices from its JSON."""
    rng = np.random.default_rng(hash(method) % 1000)
    n = len(workspace["y"])
    perm = rng.permutation(n)
    split = {
        "train": sorted(perm[: int(0.7 * n)].tolist()),
        "valid": sorted(perm[int(0.7 * n) : int(0.8 * n)].tolist()),
        "test": sorted(perm[int(0.8 * n) :].tolist()),
    }
    (ev.SPLIT_DIR / workspace["endpoint"] / "splits" / f"{method}__seed0.json").write_text(
        json.dumps(split)
    )
    r = ev.run_cell(workspace["endpoint"], method, 0, "lightgbm",
                    features=workspace["features"], y=workspace["y"])
    assert r["test_indices"] == split["test"]
    assert r["y_true"] == [float(v) for v in workspace["y"][split["test"]]]


def test_records_the_feature_kind_each_model_used(workspace):
    r_tree = ev.run_cell(workspace["endpoint"], "random", 0, "catboost",
                         features=workspace["features"], y=workspace["y"])
    r_clm = ev.run_cell(workspace["endpoint"], "random", 0, "chemberta_mlp",
                        features=workspace["features"], y=workspace["y"])
    assert r_tree["feature_kind"] == "fingerprint_descriptors"
    assert r_clm["feature_kind"] == "chemberta"


def test_feature_row_misalignment_would_destroy_the_signal(workspace):
    """Sanity: a shuffled feature matrix (the classic alignment bug) collapses
    the score. Confirms the positive-control test above has teeth."""
    x = workspace["features"]["fingerprint_descriptors"].copy()
    rng = np.random.default_rng(7)
    x_shuf = x[rng.permutation(len(x))]
    r = ev.run_cell(
        workspace["endpoint"], "random", 0, "xgboost",
        features={"fingerprint_descriptors": x_shuf, "chemberta": workspace["features"]["chemberta"]},
        y=workspace["y"],
    )
    assert r["primary_score"] < 0.7


def test_summary_csv_is_rebuilt_from_cells(workspace, monkeypatch):
    for model in ("catboost", "xgboost"):
        r = ev.run_cell(workspace["endpoint"], "random", 0, model,
                        features=workspace["features"], y=workspace["y"])
        (ev.RAW_METRICS / f"{ev._tag(workspace['endpoint'], 'random', 0, model)}.json").write_text(
            json.dumps(r)
        )
    df = ev.rebuild_summary()
    assert len(df) == 2
    assert set(df["model"]) == {"catboost", "xgboost"}
    assert (ev.RAW_METRICS / "all_metrics.csv").exists()
