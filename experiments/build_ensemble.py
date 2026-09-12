"""Post-hoc unweighted-mean ensemble across the 9 core models.

    python -m experiments.build_ensemble

Built directly from the already-committed per-cell raw predictions in
``results/raw_metrics/`` -- no retraining. For every (endpoint, method, seed)
cell, averages the 9 core models' ``y_pred`` (probabilities for
classification, raw predictions for regression) and re-scores the mean
against ``y_true`` with the endpoint's primary metric.

This is a candidate answer to "how do you improve generalisation to novel
compounds in practice", tested against this study's own axis-difficulty
sweep rather than argued in the abstract: does a simple, diversity-only
ensemble across model families degrade *more slowly* than any single member
as the split gets harder, and does it ever land in last place?

Writes ``results/analysis/ensemble_metrics.csv`` (one row per
endpoint/method/seed, comparable in shape to ``all_metrics.csv``) and
``results/analysis/ensemble_summary.csv`` (robustness slopes for the
ensemble vs. every single model, overall and per axis).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.analysis import AXES, ANALYSIS_DIR, PROCESSED, _slope_with_ci
from src.data_loading import ENDPOINTS
from src.metrics import primary_score
from src.models import MODEL_NAMES
from src.splits import SEEDS, SPLIT_METHODS

ROOT = Path(__file__).resolve().parents[1]
RAW_METRICS = ROOT / "results" / "raw_metrics"
ENSEMBLE_NAME = "ensemble_mean9"


def _load_cell(endpoint: str, method: str, seed: int, model: str) -> dict | None:
    path = RAW_METRICS / f"{endpoint}__{method}__seed{seed}__{model}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


def build_ensemble_metrics() -> pd.DataFrame:
    rows = []
    skipped = []
    for endpoint, ep in ENDPOINTS.items():
        for method in SPLIT_METHODS:
            for seed in SEEDS:
                cells = [_load_cell(endpoint, method, seed, m) for m in MODEL_NAMES]
                if any(c is None for c in cells):
                    skipped.append((endpoint, method, seed))
                    continue
                test_idx = cells[0]["test_indices"]
                if any(c["test_indices"] != test_idx for c in cells[1:]):
                    raise RuntimeError(
                        f"test-set mismatch across models for {endpoint}/{method}/seed{seed}"
                    )
                y_true = np.asarray(cells[0]["y_true"], dtype=float)
                preds = np.stack([np.asarray(c["y_pred"], dtype=float) for c in cells])
                mean_pred = preds.mean(axis=0)
                score = primary_score(ep.task, y_true, mean_pred)
                rows.append(
                    {
                        "endpoint": endpoint,
                        "method": method,
                        "seed": seed,
                        "model": ENSEMBLE_NAME,
                        "primary_metric": cells[0]["primary_metric"],
                        "primary_score": score,
                        "n_test": len(y_true),
                    }
                )
    if skipped:
        print(f"  [warn] {len(skipped)} cells skipped (missing member model), e.g. {skipped[:3]}")
    return pd.DataFrame(rows)


def _merge_difficulty(m: pd.DataFrame) -> pd.DataFrame:
    diff = pd.concat(
        [
            pd.read_csv(PROCESSED / ep / "split_difficulty.csv")[
                ["endpoint", "method", "seed", "difficulty"]
            ]
            for ep in ENDPOINTS
            if (PROCESSED / ep / "split_difficulty.csv").exists()
        ],
        ignore_index=True,
    )
    return m.merge(diff, on=["endpoint", "method", "seed"], how="left")


def summarise(ensemble: pd.DataFrame, all_metrics: pd.DataFrame) -> pd.DataFrame:
    """Robustness slope (overall + per axis) for the ensemble and every single
    model, per endpoint, so the ensemble's degradation rate can be read off
    against the flattest and steepest individual members directly.

    ``all_metrics`` should already be filtered to whichever single models the
    ensemble is to be ranked against (the caller's job -- this function just
    pools and ranks whatever it is given, so it is agnostic to any particular
    model registry and testable on synthetic model names)."""
    rng = np.random.default_rng(0)
    pool = pd.concat([ensemble, all_metrics], ignore_index=True)
    rows = []
    for (ep, model), sub in pool.groupby(["endpoint", "model"]):
        row = {"endpoint": ep, "model": model, "axis": "overall", **_slope_with_ci(sub, rng)}
        rows.append(row)
        for axis, methods in AXES.items():
            asub = sub[sub["method"].isin(methods)]
            if asub["method"].nunique() < 2:
                continue
            rows.append({"endpoint": ep, "model": model, "axis": axis, **_slope_with_ci(asub, rng)})
    out = pd.DataFrame(rows)

    # rank (1 = flattest = most robust) within each (endpoint, axis) block,
    # so "does the ensemble ever rank worst" is a direct column read.
    out["robustness_rank"] = (
        out.groupby(["endpoint", "axis"])["slope"].rank(ascending=False, method="min").astype(int)
    )
    return out.sort_values(["endpoint", "axis", "robustness_rank"]).reset_index(drop=True)


def main() -> None:
    print("Building ensemble predictions from committed raw_metrics/ (no retraining)...")
    ensemble = build_ensemble_metrics()
    ensemble = _merge_difficulty(ensemble)
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    ensemble.to_csv(ANALYSIS_DIR / "ensemble_metrics.csv", index=False)
    print(f"  wrote {ANALYSIS_DIR / 'ensemble_metrics.csv'} ({len(ensemble)} rows)")

    all_metrics = pd.read_csv(ROOT / "results" / "raw_metrics" / "all_metrics.csv")
    all_metrics = all_metrics[all_metrics["model"].isin(MODEL_NAMES)]
    all_metrics = _merge_difficulty(all_metrics)
    summary = summarise(ensemble, all_metrics)
    summary["n_models"] = summary.groupby(["endpoint", "axis"])["model"].transform("count")
    summary.to_csv(ANALYSIS_DIR / "ensemble_summary.csv", index=False)
    print(f"  wrote {ANALYSIS_DIR / 'ensemble_summary.csv'} ({len(summary)} rows)")

    ens = summary[summary["model"] == ENSEMBLE_NAME]

    print("\n--- ensemble rank (1 = flattest/most robust) per endpoint, overall + per axis ---")
    print(ens[["endpoint", "axis", "slope", "robustness_rank", "n_models"]].to_string(index=False))

    n_worst = int((ens["robustness_rank"] == ens["n_models"]).sum())
    n_best = int((ens["robustness_rank"] == 1).sum())
    print(
        f"\nEnsemble is flattest (rank 1) in {n_best}/{len(ens)} and last "
        f"(worst/steepest) in {n_worst}/{len(ens)} (endpoint, axis) blocks."
    )


if __name__ == "__main__":
    main()
