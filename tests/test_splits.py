"""Split correctness.

The study's whole claim rests on the splits being (a) leak-free and (b)
ordered by difficulty. These tests check both on synthetic molecules (fast) and,
when the cache exists, on the real generated splits.
"""

from __future__ import annotations

import json

import numpy as np
import pytest

from src.data_loading import ENDPOINTS
from src.splits import (
    _chemspace_outlyingness,
    _ecfp,
    _property_outlyingness,
    chemspace_split,
    cluster_split,
    make_split,
    nearest_neighbor_similarity,
    property_split,
    random_split,
)

ALL_METHODS = [
    "random", "cluster_0.8", "scaffold", "cluster_0.6", "cluster_0.4",
    "property_0.6", "property_0.4", "property_0.25",
    "chemspace_0.6", "chemspace_0.4", "chemspace_0.25",
]
from tests.conftest import PROCESSED, require_processed

# a set with clear structural families: alkanes, benzenes, carboxylic acids
FAMILY_SMILES = (
    ["CCCC", "CCCCC", "CCCCCC", "CCCCCCC", "CCCCCCCC", "CCCCCCCCC"]
    + ["c1ccccc1", "Cc1ccccc1", "CCc1ccccc1", "CCCc1ccccc1", "Clc1ccccc1", "Brc1ccccc1"]
    + ["CC(=O)O", "CCC(=O)O", "CCCC(=O)O", "CCCCC(=O)O", "OC(=O)CCCC(=O)O", "OC(=O)c1ccccc1"]
)


def _disjoint_and_complete(idx: dict[str, list[int]], n: int) -> None:
    tr, va, te = set(idx["train"]), set(idx["valid"]), set(idx["test"])
    assert tr.isdisjoint(va) and tr.isdisjoint(te) and va.isdisjoint(te)
    assert tr | va | te == set(range(n))


def test_random_split_disjoint_and_seed_behaviour():
    smi = FAMILY_SMILES
    a = random_split(smi, seed=0)
    _disjoint_and_complete(a, len(smi))
    assert random_split(smi, seed=0) == a           # deterministic
    assert random_split(smi, seed=1) != a           # seed actually matters


def test_cluster_split_keeps_clusters_together_and_is_harder_than_random():
    smi = FAMILY_SMILES
    fps = _ecfp(smi)

    nn_random = nearest_neighbor_similarity(
        random_split(smi, 0)["train"], random_split(smi, 0)["test"], fps
    )
    hard = cluster_split(smi, seed=0, threshold=0.4)
    _disjoint_and_complete(hard, len(smi))
    nn_hard = nearest_neighbor_similarity(hard["train"], hard["test"], fps)

    # a strict cluster split must not leave test molecules as close to train as
    # a random split does
    assert np.nanmedian(nn_hard) <= np.nanmedian(nn_random) + 1e-9


def test_lower_threshold_gives_coarser_clusters():
    """The mechanism behind the difficulty sweep: a lower similarity threshold
    merges more molecules per cluster, so there are fewer clusters."""
    from src.splits import _butina_clusters

    smi = FAMILY_SMILES * 4
    fps = _ecfp(smi)
    n_clusters = [len(_butina_clusters(fps, cutoff=1.0 - thr)) for thr in (0.8, 0.6, 0.4)]
    assert n_clusters[0] >= n_clusters[1] >= n_clusters[2]
    assert n_clusters[2] < n_clusters[0]  # strictly coarser at the hard end


def test_property_split_puts_outliers_in_test():
    # build a set with a clear property gradient: small alkanes ... large PEG-ish
    smi = (
        ["C", "CC", "CCC", "CCCC", "CCCCC", "CCCCCC"]
        + ["c1ccccc1", "Cc1ccccc1", "CCc1ccccc1"]
        + ["OCCOCCOCCOCCOCCOCCO", "OCCOCCOCCOCCOCCOCCOCCOCCO",
           "O=C(O)CCCCCCCCCCCCCCCCC", "NCCNCCNCCNCCNCCN"]
    ) * 3
    d = _property_outlyingness(smi)
    idx = property_split(smi, seed=0, tail=0.25)
    _disjoint_and_complete(idx, len(smi))
    # test molecules are, on average, more property-outlying than training ones
    assert d[idx["test"]].mean() > d[idx["train"]].mean()


def test_property_split_tail_controls_concentration():
    smi = FAMILY_SMILES * 4
    d = _property_outlyingness(smi)
    mild = property_split(smi, seed=0, tail=0.6)
    strict = property_split(smi, seed=0, tail=0.25)
    assert d[strict["test"]].mean() >= d[mild["test"]].mean()


def test_property_outlyingness_is_deterministic_and_per_molecule():
    smi = FAMILY_SMILES
    a = _property_outlyingness(smi)
    b = _property_outlyingness(list(smi))
    np.testing.assert_array_equal(a, b)
    assert np.isfinite(a).all() and (a >= 0).all()


def test_property_split_seed_changes_the_test_set():
    smi = FAMILY_SMILES * 4
    a = property_split(smi, seed=0, tail=0.6)
    assert property_split(smi, seed=0, tail=0.6) == a
    assert property_split(smi, seed=1, tail=0.6) != a


def test_chemspace_split_puts_outliers_in_test():
    # a handful of alkanes/benzenes plus a few large, unusual macrocycle-ish
    # outliers -- outlying in fingerprint/PCA space, not just by size.
    smi = (
        ["CCCC", "CCCCC", "CCCCCC", "c1ccccc1", "Cc1ccccc1", "CCc1ccccc1"] * 4
        + ["O=C1CCCCCCCCCCCCCCCCC1", "c1ccc2c(c1)ccc1ccccc12",
           "C1CC2CCC1CC2", "FC(F)(F)c1ccc(cc1)S(=O)(=O)N"]
    )
    d = _chemspace_outlyingness(smi)
    idx = chemspace_split(smi, seed=0, tail=0.25)
    _disjoint_and_complete(idx, len(smi))
    assert d[idx["test"]].mean() > d[idx["train"]].mean()


def test_chemspace_split_tail_controls_concentration():
    smi = FAMILY_SMILES * 4
    d = _chemspace_outlyingness(smi)
    mild = chemspace_split(smi, seed=0, tail=0.6)
    strict = chemspace_split(smi, seed=0, tail=0.25)
    assert d[strict["test"]].mean() >= d[mild["test"]].mean()


def test_chemspace_outlyingness_is_deterministic_and_per_molecule():
    smi = FAMILY_SMILES * 4
    a = _chemspace_outlyingness(smi)
    b = _chemspace_outlyingness(list(smi))
    np.testing.assert_array_equal(a, b)
    assert np.isfinite(a).all() and (a >= 0).all()


def test_chemspace_split_seed_changes_the_test_set():
    smi = FAMILY_SMILES * 4
    a = chemspace_split(smi, seed=0, tail=0.6)
    assert chemspace_split(smi, seed=0, tail=0.6) == a
    assert chemspace_split(smi, seed=1, tail=0.6) != a


def test_nearest_neighbor_similarity_values():
    # identical molecule in train -> similarity 1.0; unrelated -> low
    smi = ["c1ccccc1", "CCCCCCCC", "c1ccccc1"]
    fps = _ecfp(smi)
    nn = nearest_neighbor_similarity(train_idx=[0, 1], query_idx=[2], fps=fps)
    assert nn[0] == pytest.approx(1.0)
    nn2 = nearest_neighbor_similarity(train_idx=[1], query_idx=[0], fps=fps)
    assert nn2[0] < 0.3


def test_unparseable_smiles_are_placed_not_dropped():
    smi = [*FAMILY_SMILES, "not_a_molecule", "also~~bad"]
    idx = cluster_split(smi, seed=0, threshold=0.6)
    _disjoint_and_complete(idx, len(smi))


# --------------------------------------------------------------------------- #
# checks against the real generated splits
# --------------------------------------------------------------------------- #
@pytest.mark.slow
@pytest.mark.parametrize("endpoint", list(ENDPOINTS))
@pytest.mark.parametrize("method", ALL_METHODS)
def test_real_splits_are_leak_free(endpoint, method):
    require_processed(endpoint)
    from src.data_loading import load_endpoint

    n = len(load_endpoint(endpoint))
    for seed in range(5):
        f = PROCESSED / endpoint / "splits" / f"{method}__seed{seed}.json"
        s = json.loads(f.read_text())
        _disjoint_and_complete({k: s[k] for k in ("train", "valid", "test")}, n)
        frac = (0.7, 0.1, 0.2)
        for part, want in zip(("train", "valid", "test"), frac):
            assert abs(s[f"n_{part}"] / n - want) < 0.06


@pytest.mark.slow
@pytest.mark.parametrize("endpoint", list(ENDPOINTS))
def test_real_scaffold_split_separates_scaffolds(endpoint):
    """<2% of test molecules may share a Bemis-Murcko scaffold with train."""
    require_processed(endpoint)
    from rdkit import Chem
    from rdkit.Chem.Scaffolds import MurckoScaffold

    from src.data_loading import load_endpoint

    smi = load_endpoint(endpoint)["smiles"].tolist()

    def scaffold(s: str) -> str:
        m = Chem.MolFromSmiles(s)
        return "" if m is None else MurckoScaffold.MurckoScaffoldSmiles(mol=m)

    scaffolds = [scaffold(s) for s in smi]
    s = json.loads((PROCESSED / endpoint / "splits" / "scaffold__seed0.json").read_text())
    train_scaf = {scaffolds[i] for i in s["train"] if scaffolds[i]}
    shared = sum(1 for i in s["test"] if scaffolds[i] and scaffolds[i] in train_scaf)
    assert shared / len(s["test"]) < 0.02


@pytest.mark.slow
@pytest.mark.parametrize("endpoint", list(ENDPOINTS))
def test_real_difficulty_ordering(endpoint):
    require_processed(endpoint)
    import pandas as pd

    t = pd.read_csv(PROCESSED / endpoint / "split_difficulty.csv")
    d = t.groupby("method")["difficulty"].mean()
    # all three sweeps must get monotonically harder
    assert d["cluster_0.8"] < d["cluster_0.6"] < d["cluster_0.4"]
    assert d["property_0.6"] < d["property_0.4"] < d["property_0.25"]
    assert d["chemspace_0.6"] < d["chemspace_0.4"] < d["chemspace_0.25"]
    # and all three must clear the random baseline at their hard end
    assert d["random"] < d["cluster_0.4"]
    assert d["random"] < d["property_0.25"]
    assert d["random"] < d["chemspace_0.25"]


def test_make_split_rejects_unknown_method():
    with pytest.raises(ValueError):
        make_split("cluster", ["CCO"], 0, endpoint="BBB_Martins")
