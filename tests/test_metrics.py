"""Metrics must have the right sign and range.

A sign error here (or in a model's ``predict``) would silently invert every
ranking in the study, so these are deliberately blunt.
"""

from __future__ import annotations

import numpy as np
import pytest

from src.metrics import compute_metrics, primary_score


def test_roc_auc_perfect_inverted_random():
    y = np.array([0, 0, 0, 1, 1, 1], dtype=float)
    perfect = np.array([0.1, 0.2, 0.3, 0.7, 0.8, 0.9])
    assert compute_metrics("classification", y, perfect)["roc_auc"] == pytest.approx(1.0)
    # inverted probabilities -> AUC 0, catches P(class 0) vs P(class 1) mix-ups
    assert compute_metrics("classification", y, 1 - perfect)["roc_auc"] == pytest.approx(0.0)

    rng = np.random.default_rng(0)
    aucs = [
        compute_metrics("classification", y, rng.random(6))["roc_auc"] for _ in range(200)
    ]
    assert 0.3 < np.mean(aucs) < 0.7


def test_spearman_sign_and_monotone_invariance():
    rng = np.random.default_rng(0)
    y = rng.normal(size=50)
    assert primary_score("regression", y, y.copy()) == pytest.approx(1.0)
    assert primary_score("regression", y, -y) == pytest.approx(-1.0)
    # Spearman is invariant to any increasing transform of the prediction
    assert primary_score("regression", y, np.exp(y)) == pytest.approx(1.0)


def test_classification_predictions_must_be_probabilities():
    y = np.array([0, 1, 0, 1], dtype=float)
    with pytest.raises(ValueError):
        compute_metrics("classification", y, np.array([np.nan, 1, 0, 1]))


def test_regression_rmse_mae_basic():
    y = np.array([1.0, 2.0, 3.0])
    m = compute_metrics("regression", y, y + 1.0)
    assert m["rmse"] == pytest.approx(1.0)
    assert m["mae"] == pytest.approx(1.0)
