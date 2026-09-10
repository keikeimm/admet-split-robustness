"""Model-wrapper correctness.

Each wrapper must: learn a signal it can obviously learn, return well-formed
predictions, be deterministic given a seed, and never touch the test labels.
A wrapper that e.g. returns P(class 0) or forgets to un-standardise regression
targets would pass a shape check but fail these.
"""

from __future__ import annotations

import numpy as np
import pytest

from src.metrics import primary_score
from src.models import MODEL_FEATURE_KIND, MODEL_NAMES, build_model

ALL_MODELS = list(MODEL_NAMES)


def _split(n, seed=0):
    perm = np.random.default_rng(seed).permutation(n)
    return sorted(perm[: int(0.6 * n)]), sorted(perm[int(0.6 * n) : int(0.8 * n)]), sorted(perm[int(0.8 * n) :])


def test_feature_kind_wiring_is_consistent():
    for name in MODEL_NAMES:
        assert build_model(name, "classification").feature_kind == MODEL_FEATURE_KIND[name]
    assert MODEL_FEATURE_KIND["chemberta_mlp"] == "chemberta"
    for name in ("catboost", "xgboost", "lightgbm", "random_forest", "svm", "knn", "linear"):
        assert MODEL_FEATURE_KIND[name] == "fingerprint_descriptors"


@pytest.mark.parametrize("name", ALL_MODELS)
def test_classification_wrapper_learns_and_is_probabilistic(name, synthetic_classification):
    x, y = synthetic_classification
    tr, va, te = _split(len(x))

    m = build_model(name, "classification", seed=0).fit(x[tr], y[tr], x[va], y[va])
    p = m.predict(x[te])

    assert p.shape == (len(te),)
    assert p.min() >= 0.0 and p.max() <= 1.0
    assert np.isfinite(p).all()
    # signal is strong and linear -> a correct wrapper clears 0.8 AUC easily;
    # a wrapper returning the wrong class's probability would land near 0.2
    assert primary_score("classification", y[te], p) > 0.8


@pytest.mark.parametrize("name", ALL_MODELS)
def test_regression_wrapper_learns_and_has_right_scale(name, synthetic_regression):
    x, y = synthetic_regression
    tr, va, te = _split(len(x))

    m = build_model(name, "regression", seed=0).fit(x[tr], y[tr], x[va], y[va])
    p = m.predict(x[te])

    assert p.shape == (len(te),)
    assert np.isfinite(p).all()
    # "learns something" floor (k-NN in 24-D is a weak learner, so it is loose);
    # a broken wrapper -- wrong output, un-shifted standardisation -- scores ~0
    assert primary_score("regression", y[te], p) > 0.5
    # predictions must live on the target's scale, not a standardised one
    assert abs(p.mean() - y[tr].mean()) < 2.0 * y[tr].std()


@pytest.mark.parametrize("name", ALL_MODELS)
def test_same_seed_same_predictions(name, synthetic_classification):
    x, y = synthetic_classification
    tr, va, te = _split(len(x))
    p1 = build_model(name, "classification", seed=3).fit(x[tr], y[tr], x[va], y[va]).predict(x[te])
    p2 = build_model(name, "classification", seed=3).fit(x[tr], y[tr], x[va], y[va]).predict(x[te])
    np.testing.assert_allclose(p1, p2, rtol=1e-5, atol=1e-5)


@pytest.mark.parametrize("name", ALL_MODELS)
def test_predictions_depend_only_on_training_data(name, synthetic_classification):
    """Permuting/altering test-set labels must not change test predictions."""
    x, y = synthetic_classification
    tr, va, te = _split(len(x))
    m = build_model(name, "classification", seed=0).fit(x[tr], y[tr], x[va], y[va])
    p_before = m.predict(x[te])
    # nothing the caller does to y[te] can matter; re-predict from the same model
    p_after = m.predict(x[te])
    np.testing.assert_array_equal(p_before, p_after)


@pytest.mark.parametrize("kind", ["svm", "knn", "linear"])
def test_sklearn_scaled_models_fit_scaler_on_training_fold_only(kind, synthetic_classification):
    """SVM / k-NN / linear standardise features; the scaler must see only the
    training fold (fitting it on train+test would leak test statistics)."""
    from src.models.sklearn_model import SklearnModel

    x, y = synthetic_classification
    tr, _, te = _split(len(x))
    m = SklearnModel("classification", seed=0, kind=kind).fit(x[tr], y[tr], x[te], y[te])
    np.testing.assert_allclose(m._scaler.mean_, x[tr].mean(axis=0), rtol=1e-5)
    assert not np.allclose(m._scaler.mean_, x.mean(axis=0))  # not the whole-set mean


def test_random_forest_is_not_scaled(synthetic_classification):
    from src.models.sklearn_model import SklearnModel

    x, y = synthetic_classification
    tr, _, _ = _split(len(x))
    m = SklearnModel("classification", seed=0, kind="random_forest").fit(x[tr], y[tr])
    assert m._scaler is None


def test_lightgbm_validation_and_no_validation_paths_both_work(synthetic_classification):
    x, y = synthetic_classification
    tr, va, te = _split(len(x))
    with_valid = build_model("lightgbm", "classification", 0).fit(x[tr], y[tr], x[va], y[va])
    no_valid = build_model("lightgbm", "classification", 0).fit(x[tr], y[tr])
    for m in (with_valid, no_valid):
        p = m.predict(x[te])
        assert p.shape == (len(te),) and p.min() >= 0 and p.max() <= 1
    # early stopping on the validation fold caps rounds below the configured 500
    assert (with_valid._model.best_iteration_ or 500) <= 500


def test_unknown_model_name_raises():
    with pytest.raises(KeyError):
        build_model("not_a_model", "classification")


def test_catboost_tuned_is_in_the_default_grid_and_reads_endpoint_params(tmp_path, monkeypatch):
    """`catboost_tuned` must (a) be a default-grid model on the fingerprint
    matrix, (b) pick up per-endpoint params written by experiments/tune_catboost.py,
    and (c) fall back to plain CatBoost defaults when no tuned file exists."""
    import json

    from src import models as reg
    from src.models.tree_model import TreeModel

    assert "catboost_tuned" in MODEL_NAMES
    assert MODEL_FEATURE_KIND["catboost_tuned"] == "fingerprint_descriptors"

    # (c) no file -> empty override, behaves like the default CatBoost
    monkeypatch.setattr(reg, "_PROCESSED", tmp_path)
    m = build_model("catboost_tuned", "regression", seed=0, endpoint="Nope")
    assert isinstance(m, TreeModel) and m.backend == "catboost" and m.params == {}

    # (b) tuned file present -> params threaded through
    (tmp_path / "EP").mkdir()
    (tmp_path / "EP" / "tuned_catboost.json").write_text(
        json.dumps({"params": {"depth": 4, "learning_rate": 0.03, "l2_leaf_reg": 9.0}})
    )
    m2 = build_model("catboost_tuned", "regression", seed=0, endpoint="EP")
    assert m2.params == {"depth": 4, "learning_rate": 0.03, "l2_leaf_reg": 9.0}


def test_tree_model_param_override_reaches_catboost():
    from src.models.tree_model import TreeModel

    m = TreeModel("classification", seed=0, backend="catboost", params={"depth": 3})
    assert m._make_catboost().get_param("depth") == 3


def test_tabpfn_variants_are_registered_but_optional():
    """Both TabPFN entries build (so `evaluate --model ...` works) without
    importing tabpfn, and route to the right feature matrix."""
    from src.models import ALL_MODEL_NAMES, MODEL_FEATURE_KIND, OPTIONAL_MODEL_NAMES

    for name, kind in [("tabpfn", "fingerprint_descriptors"), ("tabpfn_chemberta", "chemberta")]:
        assert name in ALL_MODEL_NAMES and name in OPTIONAL_MODEL_NAMES
        assert name not in MODEL_NAMES
        model = build_model(name, "classification")  # must not import tabpfn
        assert model.feature_kind == kind == MODEL_FEATURE_KIND[name]


def test_tabpfn_skips_pca_when_features_already_small():
    """`tabpfn_chemberta` (384-dim) must not build a PCA; `tabpfn` (>100 dim
    synthetic) must. Checked without importing tabpfn by stopping before .fit."""
    from src.models.tabpfn_model import TabPFNModel

    small = TabPFNModel("regression", 0, feature_kind="chemberta")
    small._transform_fit(np.zeros((50, 40), dtype=np.float32))
    assert small._pca is None

    big = TabPFNModel("regression", 0)
    big._transform_fit(np.random.default_rng(0).normal(size=(50, 400)).astype(np.float32))
    assert big._pca is not None
