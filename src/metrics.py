"""Scoring.

The primary metric per endpoint matches the TDC leaderboard:

  - classification (``BBB_Martins``)          -> ROC-AUC
  - regression     (``Clearance_Hepatocyte_AZ``) -> Spearman rho

``compute_metrics`` also returns a few secondary metrics for context; only the
primary one drives the rankings in ``analysis.py``.

Convention: for classification, ``y_pred`` is P(y = 1); for regression it is the
predicted value.
"""

from __future__ import annotations

import numpy as np

PRIMARY_METRIC = {"classification": "roc_auc", "regression": "spearman"}


def compute_metrics(task: str, y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    if y_true.shape != y_pred.shape:
        raise ValueError(f"shape mismatch: y_true {y_true.shape} vs y_pred {y_pred.shape}")
    if not np.isfinite(y_pred).all():
        raise ValueError("y_pred contains non-finite values")

    if task == "classification":
        from sklearn.metrics import average_precision_score, roc_auc_score

        return {
            "roc_auc": float(roc_auc_score(y_true, y_pred)),
            "average_precision": float(average_precision_score(y_true, y_pred)),
            "accuracy": float(np.mean((y_pred >= 0.5) == (y_true >= 0.5))),
        }

    if task == "regression":
        from scipy.stats import pearsonr, spearmanr

        resid = y_pred - y_true
        return {
            "spearman": float(spearmanr(y_true, y_pred).statistic),
            "pearson": float(pearsonr(y_true, y_pred).statistic),
            "rmse": float(np.sqrt(np.mean(resid**2))),
            "mae": float(np.mean(np.abs(resid))),
        }

    raise ValueError(f"unknown task {task!r}")


def primary_score(task: str, y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return compute_metrics(task, y_true, y_pred)[PRIMARY_METRIC[task]]
