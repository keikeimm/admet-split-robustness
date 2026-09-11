"""Train/valid/test split strategies of varying generalisation difficulty.

The study sweeps the split from "easy" to "hard" along three independent axes:

* **structural distance** — ``random`` < ``cluster_0.8`` < ``scaffold`` ~
  ``cluster_0.6`` < ``cluster_0.4`` (ECFP4 Tanimoto + Bemis-Murcko scaffold);
* **physicochemical extrapolation** — ``property_0.6`` < ``property_0.4`` <
  ``property_0.25``: the test set is increasingly concentrated on the molecules
  furthest from the dataset centroid in a standardised 8-descriptor property
  space (MW, cLogP, TPSA, HBD, HBA, rotatable bonds, FractionCSP3, aromatic
  rings). This axis is deliberately *not* fingerprint-based, so it checks that
  any ranking instability is not an artefact of the Tanimoto metric.
* **chemical-space extrapolation** — ``chemspace_0.6`` < ``chemspace_0.4`` <
  ``chemspace_0.25``: the same rank-based tail-sampling mechanism as the
  property axis, but the outlyingness is Euclidean distance from the centroid
  of a whitened PCA embedding of the ECFP4 fingerprint (components retaining
  >=80% of the bit-vector variance), rather than of the 8 physicochemical
  descriptors. It is fingerprint-based like the structural axis, but
  rank/extrapolation-based like the property axis -- a continuous operationalisation
  of the "chemical space" alternative to scaffold splits proposed by Guo et al.

Every strategy takes a list of SMILES (``scaffold`` additionally needs the TDC
endpoint name, since it re-uses TDC's own implementation) plus a seed, and
returns positional indices ``{"train": [...], "valid": [...], "test": [...]}``
into that SMILES list, using a 70/10/20 fraction.

For every generated split we record the distribution of each test molecule's
nearest-neighbour Tanimoto similarity to the training set; ``1 - median`` of it
is the difficulty axis of the degradation curves.

Design notes
------------
* ``cluster_split`` uses Butina clustering on ECFP4 with a distance cutoff of
  ``1 - threshold``.  A *low* threshold merges whole neighbourhoods into single
  clusters, which are then kept intact on one side of the split -> large
  train/test gap -> hard.  A *high* threshold yields many tiny clusters, so
  near-duplicates end up on opposite sides -> small gap -> easy.
* ``property_split(tail)`` puts the test set inside the most property-outlying
  ``tail`` fraction of the data; a *smaller* tail packs it further into the
  extremes -> harder.
* ``chemspace_split(tail)`` is the structural analogue of ``property_split``:
  same tail-pool-then-sample mechanism, but outlyingness comes from the PCA
  embedding of ECFP4 (see ``_chemspace_outlyingness``).
* Seeds shuffle the order in which clusters / scaffolds are poured into
  test -> valid -> train (and which outliers land in test), matching TDC's
  convention of 5 seeded repeats.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

import numpy as np

FRAC: tuple[float, float, float] = (0.7, 0.1, 0.2)
ECFP_RADIUS = 2
ECFP_BITS = 2048

# The concrete split configurations evaluated in the paper, in rough
# easy -> hard order (analysis.py re-orders by measured difficulty).
SPLIT_METHODS: list[str] = [
    "random",
    "cluster_0.8",
    "property_0.6",
    "chemspace_0.6",
    "scaffold",
    "cluster_0.6",
    "property_0.4",
    "chemspace_0.4",
    "cluster_0.4",
    "property_0.25",
    "chemspace_0.25",
]
CLUSTER_THRESHOLDS = (0.4, 0.6, 0.8)
PROPERTY_TAILS = (0.25, 0.4, 0.6)
CHEMSPACE_TAILS = (0.25, 0.4, 0.6)
SEEDS = (0, 1, 2, 3, 4)

# TabPFN (experiments/run_tabpfn.py) is compute-constrained (minutes per fold),
# so it stays scoped to the two axes it was originally designed against
# (structural, property) rather than following every new axis added to
# SPLIT_METHODS -- currently that means all of SPLIT_METHODS except chemspace_*.
TABPFN_METHODS: list[str] = [m for m in SPLIT_METHODS if not m.startswith("chemspace_")]
# Minimum fraction of ECFP4 bit-vector variance the PCA embedding underlying
# ``chemspace_split`` must retain (see ``_chemspace_outlyingness``).
CHEMSPACE_PCA_VARIANCE = 0.8

# ADMET-relevant physicochemical descriptors for the property-extrapolation axis
PROPERTY_DESCRIPTORS = (
    "MolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors",
    "NumRotatableBonds", "FractionCSP3", "NumAromaticRings",
)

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


def _property_outlyingness(smiles: Sequence[str]) -> np.ndarray:
    """Euclidean distance of each molecule from the dataset centroid in a
    standardised physicochemical-property space (see PROPERTY_DESCRIPTORS)."""
    from rdkit import Chem
    from rdkit.Chem import Descriptors

    funcs = [getattr(Descriptors, name) for name in PROPERTY_DESCRIPTORS]
    rows = []
    for smi in smiles:
        mol = Chem.MolFromSmiles(smi)
        rows.append([np.nan] * len(funcs) if mol is None else [fn(mol) for fn in funcs])

    x = np.asarray(rows, dtype=float)
    mean = np.nanmean(x, axis=0)
    std = np.nanstd(x, axis=0)
    std[std == 0] = 1.0
    z = (x - mean) / std
    z[~np.isfinite(z)] = 0.0
    return np.linalg.norm(z, axis=1)


def property_split(smiles: Sequence[str], seed: int, *, tail: float) -> Indices:
    """Physicochemical-extrapolation split: the test set is drawn from the most
    property-outlying ``tail`` fraction of the data. Smaller ``tail`` -> the test
    molecules sit further into the property extremes -> stricter split."""
    n = len(smiles)
    n_test = round(FRAC[2] * n)
    n_valid = round(FRAC[1] * n)

    order = np.argsort(-_property_outlyingness(smiles))  # most outlying first
    pool = order[: max(n_test, round(tail * n))]

    rng = np.random.default_rng(seed)
    test = rng.choice(pool, size=n_test, replace=False)
    rest = rng.permutation(np.setdiff1d(np.arange(n), test))
    return {
        "train": sorted(rest[n_valid:].tolist()),
        "valid": sorted(rest[:n_valid].tolist()),
        "test": sorted(test.tolist()),
    }


def _chemspace_outlyingness(
    smiles: Sequence[str], variance: float = CHEMSPACE_PCA_VARIANCE
) -> np.ndarray:
    """Euclidean distance of each molecule from the dataset centroid in a
    whitened PCA embedding of its ECFP4 fingerprint, keeping the components
    that jointly explain at least ``variance`` of the bit-vector variance.

    Whitening (dividing each retained component by its own standard
    deviation) gives every retained direction equal weight, so this is the
    fingerprint analogue of standardising the 8 raw descriptors in
    ``_property_outlyingness`` -- in fact slightly stronger, since PCA also
    decorrelates the components first. Molecules with an unparseable SMILES
    get outlyingness 0 (so they sort last and are never selected into a test
    pool)."""
    from sklearn.decomposition import PCA

    fps = _ecfp(smiles)
    valid = [i for i, f in enumerate(fps) if f is not None]
    out = np.zeros(len(smiles))
    if len(valid) < 2:
        return out

    from rdkit import DataStructs

    bits = np.zeros((len(valid), ECFP_BITS), dtype=np.float64)
    for row, i in enumerate(valid):
        arr = np.zeros(ECFP_BITS, dtype=np.int8)
        DataStructs.ConvertToNumpyArray(fps[i], arr)
        bits[row] = arr

    n_components = min(len(valid) - 1, ECFP_BITS)
    pca = PCA(n_components=n_components, svd_solver="full", whiten=True, random_state=0)
    emb = pca.fit_transform(bits)
    cum_var = np.cumsum(pca.explained_variance_ratio_)
    k = min(int(np.searchsorted(cum_var, variance)) + 1, emb.shape[1])
    out[valid] = np.linalg.norm(emb[:, :k], axis=1)
    return out


def chemspace_split(smiles: Sequence[str], seed: int, *, tail: float) -> Indices:
    """Chemical-space-extrapolation split: the structural analogue of
    ``property_split`` -- same tail-pool-then-sample mechanism, but
    outlyingness is measured in a PCA embedding of the ECFP4 fingerprint
    instead of the 8 physicochemical descriptors (see
    ``_chemspace_outlyingness``). Smaller ``tail`` -> stricter split."""
    n = len(smiles)
    n_test = round(FRAC[2] * n)
    n_valid = round(FRAC[1] * n)

    order = np.argsort(-_chemspace_outlyingness(smiles))  # most outlying first
    pool = order[: max(n_test, round(tail * n))]

    rng = np.random.default_rng(seed)
    test = rng.choice(pool, size=n_test, replace=False)
    rest = rng.permutation(np.setdiff1d(np.arange(n), test))
    return {
        "train": sorted(rest[n_valid:].tolist()),
        "valid": sorted(rest[:n_valid].tolist()),
        "test": sorted(test.tolist()),
    }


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
    if method.startswith("chemspace_"):
        return chemspace_split(smiles, seed, tail=float(method.split("_", 1)[1]))
    if method.startswith("property_"):
        return property_split(smiles, seed, tail=float(method.split("_", 1)[1]))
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
