"""Tune one CatBoost per endpoint on its scaffold split, then freeze it.

    python -m experiments.tune_catboost [--endpoint BBB_Martins ...]

Writes ``data/processed/<endpoint>/tuned_catboost.json`` with the winning
hyperparameters. The ``catboost_tuned`` registry entry (src/models/__init__.py)
picks them up; ``build_model("catboost_tuned", ...)`` falls back to the fixed
CatBoost defaults when the file is absent.

Why this exists
---------------
A reviewer can object that "gradient-boosted trees degrade fastest on the hard
splits" is an artefact of using *untuned* trees. This baseline answers that: the
tuning is done once, on the ``scaffold`` split (seed 0) only -- the split the TDC
leaderboard actually uses -- and the resulting model is then run unchanged across
the whole difficulty sweep. So it is tuned exactly the way a leaderboard
submission would be, with no peeking at the harder splits.

Search: a fixed random sample (seeded) over a small CatBoost grid
(depth / learning_rate / l2_leaf_reg / bagging_temperature / random_strength),
scored by the endpoint's primary metric on the scaffold validation fold. Model
selection uses train -> valid; the test fold is never touched here.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from src.build_features import load_features
from src.data_loading import ENDPOINTS, load_endpoint
from src.evaluate import _load_split
from src.metrics import PRIMARY_METRIC, primary_score
from src.models.tree_model import TreeModel

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"

TUNE_SPLIT = ("scaffold", 0)  # tune on the leaderboard split only
N_CONFIGS = 24
SEARCH_SEED = 0
# During the search each candidate is scored with a shorter run (+ early
# stopping on the scaffold valid fold) -- enough to rank configs. The winning
# {depth, learning_rate, l2_leaf_reg, ...} is then frozen and used at the full
# default iteration count in the grid (see src/models/tree_model.py).
SEARCH_ITERATIONS = 300

# CatBoost search space (sampled uniformly, independently per parameter).
_GRID = {
    "depth": [4, 5, 6, 7, 8],
    "learning_rate": [0.02, 0.03, 0.05, 0.08, 0.1, 0.15],
    "l2_leaf_reg": [1.0, 3.0, 5.0, 7.0, 10.0, 20.0],
    "bagging_temperature": [0.0, 0.5, 1.0, 2.0],
    "random_strength": [1.0, 2.0, 5.0, 10.0],
}


def _sample_configs(n: int, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    seen: set[tuple] = set()
    out: list[dict] = []
    # the fixed default is always config 0, so "tuned" can never lose to it
    default = {"depth": 6, "learning_rate": 0.1, "l2_leaf_reg": 3.0}
    out.append(default)
    seen.add(tuple(sorted(default.items())))
    while len(out) < n:
        cfg = {k: (float(rng.choice(v)) if k != "depth" else int(rng.choice(v)))
               for k, v in _GRID.items()}
        key = tuple(sorted(cfg.items()))
        if key in seen:
            continue
        seen.add(key)
        out.append(cfg)
    return out


def tune_endpoint(endpoint: str) -> dict:
    ep = ENDPOINTS[endpoint]
    task = ep.task
    metric = PRIMARY_METRIC[task]

    X = load_features(endpoint, "fingerprint_descriptors")
    y = load_endpoint(endpoint)["y"].to_numpy(dtype=float)
    method, seed = TUNE_SPLIT
    split = _load_split(endpoint, method, seed)
    tr, va = split["train"], split["valid"]

    configs = _sample_configs(N_CONFIGS, SEARCH_SEED)
    t0 = time.perf_counter()
    scored = []  # (score, config_index, cfg)
    for i, cfg in enumerate(configs):
        model = TreeModel(
            task, seed=SEARCH_SEED, backend="catboost",
            params={**cfg, "iterations": SEARCH_ITERATIONS},
        )
        model.fit(X[tr], y[tr], X[va], y[va])
        score = primary_score(task, y[va], model.predict(X[va]))
        scored.append((score, i, cfg))
        print(f"  [{endpoint}] {i + 1:2d}/{len(configs)}  {metric}={score:+.4f}  {cfg}")

    default_val_score = next(s for s, i, _ in scored if i == 0)
    scored.sort(key=lambda s: s[0], reverse=True)
    best_score, _, best_cfg = scored[0]
    result = {
        "endpoint": endpoint,
        "task": task,
        "tuned_on": {"method": method, "seed": seed},
        "primary_metric": metric,
        "val_score": round(best_score, 5),
        "default_val_score": round(default_val_score, 5),
        "n_configs": len(configs),
        "search_seed": SEARCH_SEED,
        "params": best_cfg,
        "seconds": round(time.perf_counter() - t0, 1),
    }
    out = PROCESSED / endpoint / "tuned_catboost.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2))
    print(
        f"  -> {endpoint}: {metric} {result['default_val_score']:+.4f} (default) "
        f"-> {result['val_score']:+.4f} (tuned)  {best_cfg}\n"
    )
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--endpoint", action="append", choices=list(ENDPOINTS), default=None)
    ap.add_argument("--overwrite", action="store_true", help="re-tune endpoints that already have a file")
    args = ap.parse_args()
    for endpoint in args.endpoint or list(ENDPOINTS):
        out = PROCESSED / endpoint / "tuned_catboost.json"
        if out.exists() and not args.overwrite:
            print(f"  skip {endpoint} (tuned_catboost.json exists; --overwrite to redo)")
            continue
        tune_endpoint(endpoint)


if __name__ == "__main__":
    main()
