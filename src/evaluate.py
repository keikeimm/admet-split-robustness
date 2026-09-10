"""Run the model x split x endpoint x seed grid.

    python -m src.evaluate --config experiments/configs/evaluate.yaml
    python -m src.evaluate --smoke          # one cell, end-to-end check

For each grid cell this writes ``results/raw_metrics/<endpoint>__<method>__seed<k>__<model>.json``
containing the metadata, every metric, and the raw test-set predictions
(with test indices and ground truth) so ``analysis.py`` can resample them.
A flat ``results/raw_metrics/all_metrics.csv`` is (re)written from those files.

Cells whose JSON already exists are skipped unless ``--overwrite``.
"""

from __future__ import annotations

import argparse
import json
import time
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.build_features import load_features
from src.data_loading import ENDPOINTS, load_endpoint
from src.metrics import PRIMARY_METRIC, compute_metrics
from src.models import ALL_MODEL_NAMES, MODEL_FEATURE_KIND, build_model

ROOT = Path(__file__).resolve().parents[1]
RAW_METRICS = ROOT / "results" / "raw_metrics"
SPLIT_DIR = ROOT / "data" / "processed"
DEFAULT_CONFIG = ROOT / "experiments" / "configs" / "evaluate.yaml"


def _load_split(endpoint: str, method: str, seed: int) -> dict[str, list[int]]:
    path = SPLIT_DIR / endpoint / "splits" / f"{method}__seed{seed}.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} missing; run `python -m src.build_splits`")
    s = json.loads(path.read_text())
    return {k: s[k] for k in ("train", "valid", "test")}


def run_cell(
    endpoint: str,
    method: str,
    seed: int,
    model_name: str,
    *,
    features: dict[str, np.ndarray],
    y: np.ndarray,
) -> dict:
    task = ENDPOINTS[endpoint].task
    split = _load_split(endpoint, method, seed)
    tr, va, te = split["train"], split["valid"], split["test"]

    X = features[MODEL_FEATURE_KIND[model_name]]
    model = build_model(model_name, task, seed, endpoint=endpoint)

    t0 = time.perf_counter()
    model.fit(X[tr], y[tr], X[va], y[va])
    pred = model.predict(X[te])
    seconds = time.perf_counter() - t0

    metrics = compute_metrics(task, y[te], pred)
    return {
        "endpoint": endpoint,
        "task": task,
        "method": method,
        "seed": seed,
        "model": model_name,
        "feature_kind": MODEL_FEATURE_KIND[model_name],
        "n_train": len(tr),
        "n_valid": len(va),
        "n_test": len(te),
        "primary_metric": PRIMARY_METRIC[task],
        "primary_score": metrics[PRIMARY_METRIC[task]],
        "metrics": metrics,
        "seconds": round(seconds, 2),
        "test_indices": list(map(int, te)),
        "y_true": [float(v) for v in y[te]],
        "y_pred": [float(v) for v in pred],
    }


def _tag(endpoint: str, method: str, seed: int, model_name: str) -> str:
    return f"{endpoint}__{method}__seed{seed}__{model_name}"


def rebuild_summary() -> pd.DataFrame:
    rows = []
    for f in sorted(RAW_METRICS.glob("*.json")):
        r = json.loads(f.read_text())
        rows.append(
            {
                "endpoint": r["endpoint"],
                "method": r["method"],
                "model": r["model"],
                "seed": r["seed"],
                "primary_metric": r["primary_metric"],
                "primary_score": r["primary_score"],
                **{f"metric_{k}": v for k, v in r["metrics"].items()},
                "seconds": r["seconds"],
            }
        )
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(["endpoint", "method", "model", "seed"]).reset_index(drop=True)
        df.to_csv(RAW_METRICS / "all_metrics.csv", index=False)
    return df


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--endpoint", action="append", choices=list(ENDPOINTS))
    ap.add_argument("--method", action="append")
    ap.add_argument("--model", action="append", choices=list(ALL_MODEL_NAMES))
    ap.add_argument("--seed", action="append", type=int)
    ap.add_argument("--smoke", action="store_true", help="run only the first cell of the grid")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = yaml.safe_load(args.config.read_text())
    endpoints = args.endpoint or cfg["endpoints"]
    methods = args.method or cfg["methods"]
    models = args.model or cfg["models"]
    seeds = args.seed or cfg["seeds"]
    if args.smoke:
        endpoints, methods, models, seeds = endpoints[:1], methods[:1], models[:1], seeds[:1]

    RAW_METRICS.mkdir(parents=True, exist_ok=True)
    grid = list(product(endpoints, methods, seeds, models))
    print(f"{len(grid)} cells ({len(endpoints)} endpoints x {len(methods)} methods "
          f"x {len(seeds)} seeds x {len(models)} models)")

    for endpoint in endpoints:
        df = load_endpoint(endpoint)
        y = df["y"].to_numpy(dtype=float)
        features = {
            kind: load_features(endpoint, kind)
            for kind in {MODEL_FEATURE_KIND[m] for m in models}
        }
        for kind, mat in features.items():
            if mat.shape[0] != len(df):
                raise RuntimeError(
                    f"{endpoint} {kind} feature rows {mat.shape[0]} != molecules {len(df)}; "
                    "re-run `python -m src.build_features`"
                )

        for method, seed, model_name in product(methods, seeds, models):
            out = RAW_METRICS / f"{_tag(endpoint, method, seed, model_name)}.json"
            if out.exists() and not args.overwrite:
                print(f"  skip  {out.stem}")
                continue
            if args.dry_run:
                print(f"  would run  {out.stem}")
                continue

            result = run_cell(endpoint, method, seed, model_name, features=features, y=y)
            out.write_text(json.dumps(result))
            print(
                f"  {out.stem:60s} {result['primary_metric']}={result['primary_score']:.4f} "
                f"({result['seconds']:.1f}s)"
            )

    if not args.dry_run:
        summary = rebuild_summary()
        print(f"\nwrote {RAW_METRICS / 'all_metrics.csv'} ({len(summary)} rows)")


if __name__ == "__main__":
    main()
