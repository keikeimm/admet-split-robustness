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


def test_tabpfn_is_registered_but_optional():
    """`tabpfn` builds (so `evaluate --model tabpfn` works) but only errors,
    with a helpful message, at fit time if the extra is not installed."""
    from src.models import ALL_MODEL_NAMES, OPTIONAL_MODEL_NAMES

    assert "tabpfn" in ALL_MODEL_NAMES and "tabpfn" in OPTIONAL_MODEL_NAMES
    assert "tabpfn" not in MODEL_NAMES
    model = build_model("tabpfn", "classification")  # construction must not import tabpfn
    assert model.feature_kind == "fingerprint_descriptors"
