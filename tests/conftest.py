"""Shared fixtures.

The synthetic-data fixtures let the correctness tests run without any network
access or the full ~3k-molecule feature build. Tests that genuinely need the
real datasets / cached artefacts are marked ``@pytest.mark.slow`` and skip
cleanly if the cache is absent.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"

# A small, chemically varied SMILES set (drug-like + a couple of edge cases).
SMILES = [
    "CCO",                              # ethanol
    "CC(=O)O",                          # acetic acid
    "c1ccccc1",                         # benzene
    "CC(=O)Oc1ccccc1C(=O)O",            # aspirin
    "CN1C=NC2=C1C(=O)N(C)C(=O)N2C",     # caffeine
    "C1CCCCC1",                         # cyclohexane
    "CCN(CC)CC",                        # triethylamine
    "O=C(O)c1ccccc1O",                  # salicylic acid
    "CC(C)Cc1ccc(C(C)C(=O)O)cc1",       # ibuprofen
    "Clc1ccccc1",                       # chlorobenzene
    "OCC(O)CO",                         # glycerol
    "c1ccc2ccccc2c1",                   # naphthalene
]


@pytest.fixture
def smiles() -> list[str]:
    return list(SMILES)


@pytest.fixture
def synthetic_classification():
    """Linearly separable-ish binary problem: y depends on a known linear combo."""
    rng = np.random.default_rng(0)
    n, d = 400, 24
    x = rng.normal(size=(n, d)).astype(np.float32)
    w = rng.normal(size=d)
    logit = x @ w + rng.normal(scale=0.3, size=n)
    y = (logit > np.median(logit)).astype(float)
    return x, y


@pytest.fixture
def synthetic_regression():
    """y is a known smooth function of x plus light noise."""
    rng = np.random.default_rng(1)
    n, d = 400, 24
    x = rng.normal(size=(n, d)).astype(np.float32)
    w = rng.normal(size=d)
    y = (x @ w + 0.5 * x[:, 0] ** 2 + rng.normal(scale=0.1, size=n)).astype(float)
    return x, y


@pytest.fixture
def split_indices():
    """A fixed disjoint 60/20/20 split of range(400)."""
    rng = np.random.default_rng(2)
    perm = rng.permutation(400)
    return {
        "train": sorted(perm[:240].tolist()),
        "valid": sorted(perm[240:320].tolist()),
        "test": sorted(perm[320:].tolist()),
    }


def require_processed(endpoint: str) -> None:
    if not (PROCESSED / endpoint / "splits").is_dir():
        pytest.skip(f"{endpoint} splits not built; run `python -m src.build_splits`")
