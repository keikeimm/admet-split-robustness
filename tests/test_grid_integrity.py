"""Integrity checks on the *committed* grid output (``results/raw_metrics/
all_metrics.csv``), not on synthetic data.

These guard against a failure mode none of the unit tests can see: the grid
ran to completion (exit 0) but silently skipped, duplicated, or malformed a
cell -- e.g. a model name typo that fell through ``build_model``'s default,
a re-run that only partially overwrote a stale file, or a metric that came
back out of its valid range. If ``all_metrics.csv`` is missing, these are
skipped rather than failed, so a fresh clone that hasn't run ``make
reproduce`` yet still passes the fast suite.
"""

from __future__ import annotations

import pandas as pd
import pytest

from experiments.run_tabpfn import ANCHOR_ENDPOINTS
from src.data_loading import ENDPOINTS
from src.models import MODEL_NAMES, OPTIONAL_MODEL_NAMES
from src.splits import SEEDS, SPLIT_METHODS, TABPFN_METHODS

RAW_METRICS = "results/raw_metrics/all_metrics.csv"


@pytest.fixture(scope="module")
def grid():
    path = RAW_METRICS
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        pytest.skip(f"{path} not present (run `make reproduce` first)")


def _expected_core_cells() -> set[tuple[str, str, str, int]]:
    return {
        (ep, method, model, seed)
        for ep in ENDPOINTS
        for method in SPLIT_METHODS
        for model in MODEL_NAMES
        for seed in SEEDS
    }


def _expected_tabpfn_cells() -> set[tuple[str, str, str, int]]:
    return {
        (ep, method, model, seed)
        for ep in ANCHOR_ENDPOINTS
        for method in TABPFN_METHODS
        for model in OPTIONAL_MODEL_NAMES
        for seed in SEEDS
    }


def test_row_count_matches_the_designed_grid(grid):
    n_core = len(ENDPOINTS) * len(SPLIT_METHODS) * len(MODEL_NAMES) * len(SEEDS)
    n_tabpfn = len(ANCHOR_ENDPOINTS) * len(TABPFN_METHODS) * len(OPTIONAL_MODEL_NAMES) * len(SEEDS)
    assert len(grid) == n_core + n_tabpfn, (
        f"expected {n_core} core + {n_tabpfn} TabPFN = {n_core + n_tabpfn} rows, "
        f"got {len(grid)} -- a cell was silently added, duplicated, or dropped"
    )


def test_no_cell_is_missing_or_duplicated(grid):
    actual = list(zip(grid["endpoint"], grid["method"], grid["model"], grid["seed"]))
    assert len(actual) == len(set(actual)), "duplicate (endpoint, method, model, seed) cells"

    actual_set = set(actual)
    expected = _expected_core_cells() | _expected_tabpfn_cells()
    missing = expected - actual_set
    unexpected = actual_set - expected
    assert not missing, f"{len(missing)} designed cells never ran, e.g. {sorted(missing)[:5]}"
    assert not unexpected, f"{len(unexpected)} cells outside the designed grid, e.g. {sorted(unexpected)[:5]}"


def test_every_endpoint_task_and_metric_matches_its_definition(grid):
    for ep, sub in grid.groupby("endpoint"):
        want_metric = ENDPOINTS[ep].metric
        assert (sub["primary_metric"] == want_metric).all(), (
            f"{ep}: some rows report a primary_metric other than {want_metric!r}"
        )


def test_primary_score_is_finite_and_in_the_metric_range(grid):
    assert grid["primary_score"].notna().all(), "NaN primary_score somewhere in the grid"
    assert grid["primary_score"].apply(lambda v: v == v and abs(v) != float("inf")).all()

    roc_auc_rows = grid[grid["primary_metric"] == "roc_auc"]
    assert roc_auc_rows["primary_score"].between(0.0, 1.0).all(), "ROC-AUC outside [0, 1]"

    spearman_rows = grid[grid["primary_metric"] == "spearman"]
    assert spearman_rows["primary_score"].between(-1.0, 1.0).all(), "Spearman rho outside [-1, 1]"


def test_every_cell_used_a_full_seed_set_per_method(grid):
    """Catches a partial re-run: every (endpoint, method, model) triple must
    have exactly one row per seed, not e.g. 5 duplicates of seed 0."""
    counts = grid.groupby(["endpoint", "method", "model"])["seed"].nunique()
    assert (counts == len(SEEDS)).all(), (
        f"some (endpoint, method, model) triples don't have all {len(SEEDS)} seeds:\n"
        f"{counts[counts != len(SEEDS)]}"
    )
