"""Feature-extraction correctness.

The single most dangerous bug in this study is a row-order / batching mistake
that silently pairs molecule i with molecule j's features. These tests pin the
extractors down and, when the cache exists, check it row-for-row against the
live extractors.
"""

from __future__ import annotations

import numpy as np
import pytest

from src.features import ECFP_BITS, feature_names, get_fingerprint_descriptors
from tests.conftest import require_processed


def test_fingerprint_descriptor_shape_and_finiteness(smiles):
    x = get_fingerprint_descriptors(smiles)
    assert x.shape == (len(smiles), ECFP_BITS + len(feature_names()) - ECFP_BITS)
    assert x.shape[1] == len(feature_names())
    assert np.isfinite(x).all()
    assert x.dtype == np.float32


def test_ecfp_block_is_binary(smiles):
    x = get_fingerprint_descriptors(smiles)
    ecfp = x[:, :ECFP_BITS]
    assert set(np.unique(ecfp)).issubset({0.0, 1.0})


def test_fingerprint_descriptors_are_deterministic_and_per_molecule(smiles):
    a = get_fingerprint_descriptors(smiles)
    b = get_fingerprint_descriptors(smiles)
    np.testing.assert_array_equal(a, b)

    # row i must not depend on the other molecules in the batch or their order
    shuffled = list(reversed(smiles))
    c = get_fingerprint_descriptors(shuffled)
    np.testing.assert_allclose(a[0], c[-1], rtol=0, atol=0)

    # duplicate SMILES -> identical row
    dup = get_fingerprint_descriptors([smiles[0], smiles[3], smiles[0]])
    np.testing.assert_array_equal(dup[0], dup[2])


def test_known_molecular_weight():
    # MolWt is one of the descriptors; ethanol ~= 46.07
    x = get_fingerprint_descriptors(["CCO"])
    names = feature_names()
    molwt = x[0, names.index("MolWt")]
    assert molwt == pytest.approx(46.07, abs=0.1)


def test_unparseable_smiles_row_is_zero():
    x = get_fingerprint_descriptors(["CCO", "definitely not smiles"])
    assert np.all(x[1] == 0.0)
    assert np.any(x[0] != 0.0)


# --------------------------------------------------------------------------- #
# ChemBERTa (needs the model; small inputs keep it quick)
# --------------------------------------------------------------------------- #
@pytest.mark.slow
def test_chemberta_is_per_molecule_and_deterministic(smiles):
    from src.features import get_chemberta_embeddings

    few = smiles[:5]
    a = get_chemberta_embeddings(few)
    assert a.shape[0] == len(few)
    assert np.isfinite(a).all()

    # batching / padding must not leak between rows: single-molecule call must
    # reproduce the batched row
    solo = get_chemberta_embeddings([few[2]])
    np.testing.assert_allclose(a[2], solo[0], rtol=1e-4, atol=1e-4)

    # order independence
    rev = get_chemberta_embeddings(list(reversed(few)))
    np.testing.assert_allclose(a[0], rev[-1], rtol=1e-4, atol=1e-4)


# --------------------------------------------------------------------------- #
# cached artefacts vs live extractors
# --------------------------------------------------------------------------- #
@pytest.mark.slow
@pytest.mark.parametrize("endpoint", ["BBB_Martins", "Clearance_Hepatocyte_AZ"])
def test_cached_fingerprints_match_live_extractor(endpoint):
    require_processed(endpoint)
    from src.build_features import load_features
    from src.data_loading import load_endpoint

    df = load_endpoint(endpoint)
    cached = load_features(endpoint, "fingerprint_descriptors")
    assert cached.shape[0] == len(df)

    probe = [0, 7, 42, len(df) // 2, len(df) - 1]
    live = get_fingerprint_descriptors(df["smiles"].iloc[probe].tolist())
    np.testing.assert_allclose(cached[probe], live, rtol=1e-5, atol=1e-5)


@pytest.mark.slow
def test_cached_chemberta_matches_live_extractor():
    endpoint = "Clearance_Hepatocyte_AZ"
    require_processed(endpoint)
    from src.build_features import load_features
    from src.data_loading import load_endpoint
    from src.features import get_chemberta_embeddings

    df = load_endpoint(endpoint)
    cached = load_features(endpoint, "chemberta")
    assert cached.shape[0] == len(df)

    probe = [0, 13, len(df) - 1]
    live = get_chemberta_embeddings(df["smiles"].iloc[probe].tolist())
    np.testing.assert_allclose(cached[probe], live, rtol=1e-3, atol=1e-3)
