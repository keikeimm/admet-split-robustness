"""Deduplication and scaffold-index mapping.

Wrong dedup arithmetic (mean instead of median, wrong tie handling) or a broken
canonicalisation would change the labels the whole study trains on.
"""

from __future__ import annotations

import pandas as pd
import pytest

import src.data_loading as dl


def _patch_raw(monkeypatch, rows: list[dict], task: str):
    raw = pd.DataFrame(rows)
    raw["canonical"] = raw["smiles"].map(dl._canonical)

    monkeypatch.setattr(dl, "_load_raw", lambda name, path=None: raw.copy())
    monkeypatch.setitem(dl.ENDPOINTS, "TEST_EP", dl.Endpoint("TEST_EP", task, "roc_auc"))
    dl.load_endpoint.cache_clear()


def test_regression_replicates_are_median(monkeypatch):
    _patch_raw(
        monkeypatch,
        [
            {"drug_id": "A", "smiles": "CCO", "y": 1.0},
            {"drug_id": "A", "smiles": "OCC", "y": 3.0},   # same molecule, different SMILES string
            {"drug_id": "A", "smiles": "CCO", "y": 100.0},
            {"drug_id": "B", "smiles": "c1ccccc1", "y": 5.0},
        ],
        task="regression",
    )
    d = dl.load_endpoint("TEST_EP").set_index("drug_id")
    assert d.loc["A", "y"] == 3.0           # median(1, 3, 100), not the mean
    assert d.loc["A", "n_replicates"] == 3
    assert d.loc["B", "y"] == 5.0


def test_classification_majority_vote_and_tie_drop(monkeypatch):
    _patch_raw(
        monkeypatch,
        [
            {"drug_id": "maj", "smiles": "CCO", "y": 1.0},
            {"drug_id": "maj", "smiles": "CCO", "y": 1.0},
            {"drug_id": "maj", "smiles": "CCO", "y": 0.0},
            {"drug_id": "tie", "smiles": "c1ccccc1", "y": 1.0},
            {"drug_id": "tie", "smiles": "c1ccccc1", "y": 0.0},
            {"drug_id": "solo", "smiles": "CCCC", "y": 0.0},
        ],
        task="classification",
    )
    d = dl.load_endpoint("TEST_EP").set_index("drug_id")
    assert set(d.index) == {"maj", "solo"}   # 'tie' dropped
    assert d.loc["maj", "y"] == 1.0
    assert d.loc["solo", "y"] == 0.0


def test_canonicalisation_merges_equivalent_smiles(monkeypatch):
    _patch_raw(
        monkeypatch,
        [
            {"drug_id": "x", "smiles": "C(O)C", "y": 2.0},
            {"drug_id": "x", "smiles": "CCO", "y": 4.0},
            {"drug_id": "x", "smiles": "OCC", "y": 6.0},
        ],
        task="regression",
    )
    d = dl.load_endpoint("TEST_EP")
    assert len(d) == 1
    assert d.iloc[0]["n_replicates"] == 3
    assert d.iloc[0]["smiles"] == dl._canonical("CCO")


def test_load_endpoint_index_is_positional(monkeypatch):
    _patch_raw(
        monkeypatch,
        [
            {"drug_id": "A", "smiles": "CCO", "y": 1.0},
            {"drug_id": "B", "smiles": "c1ccccc1", "y": 0.0},
            {"drug_id": "C", "smiles": "CCCC", "y": 1.0},
        ],
        task="classification",
    )
    d = dl.load_endpoint("TEST_EP")
    assert list(d.index) == [0, 1, 2]


@pytest.fixture(autouse=True)
def _clear_cache():
    dl.load_endpoint.cache_clear()
    yield
    dl.load_endpoint.cache_clear()
