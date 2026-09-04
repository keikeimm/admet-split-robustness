"""Compute and cache both feature representations for each endpoint.

    python -m src.build_features [--endpoint BBB_Martins ...]

For each endpoint this writes, under ``data/processed/<endpoint>/features/``:

    fingerprint_descriptors.npy   (n_molecules, 1024 + n_descriptors) float32
    chemberta.npy                 (n_molecules, hidden_size)          float32
    meta.json                     shapes, model name, wall-clock timings

Features depend only on the deduplicated molecule set, not on any split, so they
are computed once and reused across every split/model/seed.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from src.data_loading import ENDPOINTS, load_endpoint
from src.features import (
    CHEMBERTA_MODEL,
    ECFP_BITS,
    get_chemberta_embeddings,
    get_fingerprint_descriptors,
)

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"

_KINDS = {
    "fingerprint_descriptors": "fingerprint_descriptors.npy",
    "chemberta": "chemberta.npy",
}


def features_dir(endpoint: str) -> Path:
    return PROCESSED / endpoint / "features"


def load_features(endpoint: str, kind: str) -> np.ndarray:
    """Load a cached feature matrix; raises if :mod:`build_features` has not run."""
    if kind not in _KINDS:
        raise KeyError(f"unknown feature kind {kind!r}; known: {sorted(_KINDS)}")
    path = features_dir(endpoint) / _KINDS[kind]
    if not path.exists():
        raise FileNotFoundError(f"{path} missing; run `python -m src.build_features`")
    return np.load(path)


def build_for_endpoint(endpoint: str) -> dict:
    df = load_endpoint(endpoint)
    smiles = df["smiles"].tolist()
    out_dir = features_dir(endpoint)
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    fp = get_fingerprint_descriptors(smiles)
    t_fp = time.perf_counter() - t0

    t0 = time.perf_counter()
    emb = get_chemberta_embeddings(smiles)
    t_emb = time.perf_counter() - t0

    np.save(out_dir / _KINDS["fingerprint_descriptors"], fp)
    np.save(out_dir / _KINDS["chemberta"], emb)

    meta = {
        "endpoint": endpoint,
        "n_molecules": len(smiles),
        "fingerprint_descriptors": {
            "shape": list(fp.shape),
            "ecfp_bits": ECFP_BITS,
            "n_descriptors": fp.shape[1] - ECFP_BITS,
            "seconds": round(t_fp, 1),
        },
        "chemberta": {
            "shape": list(emb.shape),
            "model": CHEMBERTA_MODEL,
            "pooling": "mean",
            "seconds": round(t_emb, 1),
        },
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2))

    print(
        f"  {endpoint:26s} n={len(smiles):5d}  "
        f"fp{tuple(fp.shape)} {t_fp:5.1f}s   "
        f"chemberta{tuple(emb.shape)} {t_emb:6.1f}s"
    )
    return meta


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--endpoint", action="append", choices=list(ENDPOINTS), default=None)
    args = ap.parse_args()

    endpoints = args.endpoint or list(ENDPOINTS)
    print("Extracting features (CPU)...")
    for endpoint in endpoints:
        build_for_endpoint(endpoint)


if __name__ == "__main__":
    main()
