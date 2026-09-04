"""Generate every train/valid/test split and its difficulty profile (Phase 2).

    python -m src.build_splits --config experiments/configs/splits.yaml

For each endpoint x method x seed this writes, under
``data/processed/<endpoint>/``:

    splits/<method>__seed<k>.json     positional indices + metadata
    nn_sim/<method>__seed<k>.npy      per-test nearest-neighbour Tanimoto sims
    split_difficulty.csv              one row per (method, seed): sizes + summary

Everything is deterministic given the config.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.data_loading import ENDPOINTS, load_endpoint
from src.splits import _ecfp, difficulty_summary, make_split, nearest_neighbor_similarity

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"
DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "experiments" / "configs" / "splits.yaml"


def build_for_endpoint(endpoint: str, methods: list[str], seeds: list[int]) -> pd.DataFrame:
    df = load_endpoint(endpoint)
    smiles = df["smiles"].tolist()
    fps = _ecfp(smiles)
    n_invalid = sum(f is None for f in fps)
    if n_invalid:
        print(f"  [warn] {n_invalid} SMILES failed to parse (kept as singletons)")

    out_dir = PROCESSED / endpoint
    (out_dir / "splits").mkdir(parents=True, exist_ok=True)
    (out_dir / "nn_sim").mkdir(parents=True, exist_ok=True)

    rows = []
    for method in methods:
        for seed in seeds:
            idx = make_split(method, smiles, seed, endpoint=endpoint)
            nn = nearest_neighbor_similarity(idx["train"], idx["test"], fps)

            tag = f"{method}__seed{seed}"
            (out_dir / "splits" / f"{tag}.json").write_text(
                json.dumps(
                    {
                        "endpoint": endpoint,
                        "method": method,
                        "seed": seed,
                        "n_total": len(smiles),
                        **{f"n_{k}": len(v) for k, v in idx.items()},
                        "train": idx["train"],
                        "valid": idx["valid"],
                        "test": idx["test"],
                    },
                    indent=0,
                )
            )
            np.save(out_dir / "nn_sim" / f"{tag}.npy", nn)

            summary = difficulty_summary(nn)
            rows.append(
                {
                    "endpoint": endpoint,
                    "method": method,
                    "seed": seed,
                    "n_train": len(idx["train"]),
                    "n_valid": len(idx["valid"]),
                    "n_test": len(idx["test"]),
                    **summary,
                }
            )
            print(
                f"  {method:12s} seed{seed}  "
                f"sizes={len(idx['train'])}/{len(idx['valid'])}/{len(idx['test'])}  "
                f"nn_sim median={summary['nn_sim_median']:.3f}  difficulty={summary['difficulty']:.3f}"
            )

    table = pd.DataFrame(rows)
    table.to_csv(out_dir / "split_difficulty.csv", index=False)
    return table


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = ap.parse_args()

    cfg = yaml.safe_load(args.config.read_text())
    endpoints = cfg.get("endpoints", list(ENDPOINTS))
    methods = cfg["methods"]
    seeds = cfg["seeds"]

    summaries = []
    for endpoint in endpoints:
        print(f"\n=== {endpoint} ===")
        summaries.append(build_for_endpoint(endpoint, methods, seeds))

    print("\n--- difficulty by method (mean over seeds) ---")
    allrows = pd.concat(summaries, ignore_index=True)
    print(
        allrows.groupby(["endpoint", "method"], sort=False)[
            ["nn_sim_median", "difficulty", "frac_test_below_0.4"]
        ]
        .mean()
        .round(3)
        .to_string()
    )


if __name__ == "__main__":
    main()
