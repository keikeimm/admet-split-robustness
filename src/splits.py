"""Train/valid/test split strategies of varying generalisation difficulty.

The study sweeps a split from "easy" to "hard":

    random  <  cluster(0.8)  <  scaffold  ~  cluster(0.6)  <  cluster(0.4)

Every strategy takes a list of SMILES (``scaffold`` additionally needs the TDC
endpoint name, since it re-uses TDC's own implementation) plus a seed, and
returns positional indices ``{"train": [...], "valid": [...], "test": [...]}``
into that SMILES list, using a 70/10/20 fraction.

For every generated split we also record the distribution of each test
molecule's nearest-neighbour Tanimoto similarity to the training set.  That
distribution is the difficulty axis of the degradation curves: the lower the
similarity, the further the test molecules sit from anything the model has
seen.

Design notes
------------
* ``cluster_split`` uses Butina clustering on ECFP4 with a distance cutoff of
  ``1 - threshold``.  A *low* threshold merges whole neighbourhoods into single
  clusters, which are then kept intact on one side of the split -> large
  train/test gap -> hard.  A *high* threshold yields many tiny clusters, so
  near-duplicates end up on opposite sides -> small gap -> easy.
* Seeds only shuffle the order in which clusters / scaffolds are poured into
  test -> valid -> train, matching TDC's convention of 5 seeded repeats.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

import numpy as np

FRAC: tuple[float, float, float] = (0.7, 0.1, 0.2)
ECFP_RADIUS = 2
ECFP_BITS = 2048

# The concrete split configurations evaluated in the paper.
SPLIT_METHODS: list[str] = [
    "random",
    "cluster_0.8",
    "scaffold",
    "cluster_0.6",
    "cluster_0.4",
]
CLUSTER_THRESHOLDS = (0.4, 0.6, 0.8)
SEEDS = (0, 1, 2, 3, 4)

Indices = dict[str, list[int]]


# --------------------------------------------------------------------------- #
# fingerprints / similarity helpers
# --------------------------------------------------------------------------- #
def _ecfp(smiles: Sequence[str], radius: int = ECFP_RADIUS, n_bits: int = ECFP_BITS):
    """ECFP4 as RDKit ``ExplicitBitVect`` objects; ``None`` for unparseable SMILES."""
    from rdkit import Chem
    from rdkit.Chem import rdFingerprintGenerator

    gen = rdFingerprintGenerator.GetMorganGenerator(radius=radius, fpSize=n_bits)
    out = []
    for smi in smiles:
        mol = Chem.MolFromSmiles(smi)
        out.append(None if mol is None else gen.GetFingerprint(mol))
    return out


def nearest_neighbor_similarity(
    train_idx: Sequence[int],
    query_idx: Sequence[int],
    fps: Sequence,
) -> np.ndarray:
    """For each query molecule, the max Tanimoto similarity to any training molecule.

    Molecules with an invalid fingerprint contribute/return ``nan``.
    """
    from rdkit import DataStructs

    train_fps = [fps[i] for i in train_idx if fps[i] is not None]
    sims = np.full(len(query_idx), np.nan)
    if not train_fps:
        return sims
    for k, qi in enumerate(query_idx):
        if fps[qi] is None:
            continue
        sims[k] = max(DataStructs.BulkTanimotoSimilarity(fps[qi], train_fps))
    return sims


def _butina_clusters(fps: list, cutoff: float) -> list[list[int]]:
    """Butina clustering; returns clusters as lists of indices into ``fps``."""
    from rdkit import DataStructs
    from rdkit.ML.Cluster import Butina

    n = len(fps)
    dists: list[float] = []
    for i in range(1, n):
        sims = DataStructs.BulkTanimotoSimilarity(fps[i], fps[:i])
        dists.extend(1.0 - s for s in sims)
    clusters = Butina.ClusterData(dists, n, cutoff, isDistData=True)
    return [list(c) for c in clusters]


# --------------------------------------------------------------------------- #
# generic "pour groups into test -> valid -> train" assignment
# --------------------------------------------------------------------------- #
def _assign_groups(groups: list[list[int]], n_total: int, seed: int) -> Indices:
    """Shuffle ``groups`` (clusters or scaffold sets) by ``seed`` and pour them
    into test, then valid, then train, never splitting a group.

    A group is skipped for a partition once it would overflow that partition's
    quota, so large clusters preferentially end up in train and test is
    enriched for small/isolated groups -- exactly the hard-generalisation
    regime this study wants to probe.
    """
    n_test = round(FRAC[2] * n_total)
    n_valid = round(FRAC[1] * n_total)

    order = list(range(len(groups)))
    random.Random(seed).shuffle(order)

    parts: Indices = {"train": [], "valid": [], "test": []}
    for gi in order:
        g = groups[gi]
        if len(parts["test"]) + len(g) <= n_test:
            parts["test"].extend(g)
        elif len(parts["valid"]) + len(g) <= n_valid:
            parts["valid"].extend(g)
        else:
            parts["train"].extend(g)
    return {k: sorted(v) for k, v in parts.items()}


# --------------------------------------------------------------------------- #
# the four split strategies
# --------------------------------------------------------------------------- #
def random_split(smiles: Sequence[str], seed: int) -> Indices:
    """Plain random 70/10/20 split. Lower bound on split difficulty."""
    n = len(smiles)
    perm = np.random.default_rng(seed).permutation(n)
    n_train = round(FRAC[0] * n)
    n_valid = round(FRAC[1] * n)
    return {
        "train": sorted(perm[:n_train].tolist()),
        "valid": sorted(perm[n_train : n_train + n_valid].tolist()),
        "test": sorted(perm[n_train + n_valid :].tolist()),
    }


def scaffold_split(smiles: Sequence[str], seed: int, *, endpoint: str) -> Indices:
    """TDC's official Bemis-Murcko scaffold split, reused verbatim (the anchor).

    ``smiles`` is accepted for interface symmetry and validated against the
    endpoint TDC loads, so callers cannot silently pass a mismatched list.
    """
    from src.data_loading import load_endpoint, tdc_scaffold_indices

    ref = load_endpoint(endpoint)["smiles"].tolist()
    if list(smiles) != ref:
        raise ValueError(
            f"`smiles` does not match TDC's {endpoint} ordering; pass "
            f"load_endpoint({endpoint!r})['smiles']."
        )
    return tdc_scaffold_indices(endpoint, seed=seed, frac=FRAC)


def cluster_split(smiles: Sequence[str], seed: int, *, threshold: float) -> Indices:
    """ECFP4 + Butina cluster split. Lower ``threshold`` -> stricter split."""
    fps = _ecfp(smiles)
    valid_pos = [i for i, f in enumerate(fps) if f is not None]
    sub_clusters = _butina_clusters([fps[i] for i in valid_pos], cutoff=1.0 - threshold)

    groups = [[valid_pos[j] for j in c] for c in sub_clusters]
    groups.extend([i] for i, f in enumerate(fps) if f is None)  # unparseable -> singletons
    return _assign_groups(groups, len(smiles), seed)


# --------------------------------------------------------------------------- #
# dispatch
# --------------------------------------------------------------------------- #
def make_split(method: str, smiles: Sequence[str], seed: int, *, endpoint: str) -> Indices:
    """Dispatch by method name (one of :data:`SPLIT_METHODS`)."""
    if method == "random":
        return random_split(smiles, seed)
    if method == "scaffold":
        return scaffold_split(smiles, seed, endpoint=endpoint)
    if method.startswith("cluster_"):
        return cluster_split(smiles, seed, threshold=float(method.split("_", 1)[1]))
    raise ValueError(f"unknown split method {method!r}; known: {SPLIT_METHODS}")


def difficulty_summary(nn_sims: np.ndarray) -> dict[str, float]:
    """Scalar descriptors of a nearest-neighbour-similarity distribution.

    ``difficulty`` (= 1 - median similarity) is the headline x-axis value; the
    quantiles are kept for the distribution plots and robustness regressions.
    """
    s = np.asarray(nn_sims, dtype=float)
    s = s[~np.isnan(s)]
    q = np.percentile(s, [10, 25, 50, 75, 90]) if s.size else np.full(5, np.nan)
    return {
        "nn_sim_mean": float(np.mean(s)) if s.size else float("nan"),
        "nn_sim_p10": float(q[0]),
        "nn_sim_p25": float(q[1]),
        "nn_sim_median": float(q[2]),
        "nn_sim_p75": float(q[3]),
        "nn_sim_p90": float(q[4]),
        "frac_test_below_0.4": float(np.mean(s < 0.4)) if s.size else float("nan"),
        "difficulty": float(1.0 - q[2]),
    }
