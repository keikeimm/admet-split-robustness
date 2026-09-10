"""Model registry.

Each entry maps a model name to a factory ``(task, seed, endpoint) -> BaseModel``
and records which cached feature matrix the model consumes.

The default grid: boosted trees (catboost / xgboost / lightgbm) and classic QSAR
baselines (random_forest / svm / knn / linear) on the fingerprint+descriptor
matrix, plus a chemical language model as a frozen feature extractor
(chemberta_mlp), plus ``catboost_tuned`` -- CatBoost with per-endpoint
hyperparameters tuned once on the scaffold split and frozen for the sweep
(see experiments/tune_catboost.py). TabPFN needs the optional ``tabpfn`` extra
and is run as a separate ~3.7 h step (see docs/related-work.md): ``tabpfn`` runs
on the fingerprint matrix, ``tabpfn_chemberta`` on the ChemBERTa embeddings.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.models.base import BaseModel
from src.models.clm_model import ChemBERTaMLP
from src.models.sklearn_model import SklearnModel
from src.models.tabpfn_model import TabPFNModel
from src.models.tree_model import TreeModel

_PROCESSED = Path(__file__).resolve().parents[2] / "data" / "processed"

# The default grid.
MODEL_NAMES = (
    "catboost",
    "xgboost",
    "lightgbm",
    "random_forest",
    "svm",
    "knn",
    "linear",
    "chemberta_mlp",
    "catboost_tuned",
)

# Registered but not in the default grid (needs `uv sync --extra tabpfn`; CPU
# inference is ~2 min per fold). Run via `make tabpfn` / experiments/run_tabpfn.py.
OPTIONAL_MODEL_NAMES = ("tabpfn", "tabpfn_chemberta")
ALL_MODEL_NAMES = MODEL_NAMES + OPTIONAL_MODEL_NAMES


def _load_tuned_catboost(endpoint: str | None) -> dict:
    """Hyperparameters written by experiments/tune_catboost.py for ``endpoint``.

    Returns ``{}`` (i.e. fall back to the fixed CatBoost defaults) when no tuned
    file exists yet -- this keeps ``build_model("catboost_tuned", ...)`` usable
    before the tuning step has run (e.g. in unit tests).
    """
    if not endpoint:
        return {}
    path = _PROCESSED / endpoint / "tuned_catboost.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text()).get("params", {})


_FACTORIES = {
    "catboost": lambda task, seed, endpoint: TreeModel(task, seed, backend="catboost"),
    "xgboost": lambda task, seed, endpoint: TreeModel(task, seed, backend="xgboost"),
    "lightgbm": lambda task, seed, endpoint: TreeModel(task, seed, backend="lightgbm"),
    "random_forest": lambda task, seed, endpoint: SklearnModel(task, seed, kind="random_forest"),
    "svm": lambda task, seed, endpoint: SklearnModel(task, seed, kind="svm"),
    "knn": lambda task, seed, endpoint: SklearnModel(task, seed, kind="knn"),
    "linear": lambda task, seed, endpoint: SklearnModel(task, seed, kind="linear"),
    "chemberta_mlp": lambda task, seed, endpoint: ChemBERTaMLP(task, seed),
    "catboost_tuned": lambda task, seed, endpoint: TreeModel(
        task, seed, backend="catboost", params=_load_tuned_catboost(endpoint)
    ),
    "tabpfn": lambda task, seed, endpoint: TabPFNModel(
        task, seed, feature_kind="fingerprint_descriptors"
    ),
    "tabpfn_chemberta": lambda task, seed, endpoint: TabPFNModel(
        task, seed, feature_kind="chemberta"
    ),
}

MODEL_FEATURE_KIND = {name: "fingerprint_descriptors" for name in ALL_MODEL_NAMES}
MODEL_FEATURE_KIND["chemberta_mlp"] = "chemberta"
MODEL_FEATURE_KIND["tabpfn_chemberta"] = "chemberta"


def build_model(name: str, task: str, seed: int = 0, endpoint: str | None = None) -> BaseModel:
    if name not in _FACTORIES:
        raise KeyError(f"unknown model {name!r}; known: {ALL_MODEL_NAMES}")
    return _FACTORIES[name](task, seed, endpoint)


__all__ = [
    "ALL_MODEL_NAMES",
    "MODEL_FEATURE_KIND",
    "MODEL_NAMES",
    "OPTIONAL_MODEL_NAMES",
    "BaseModel",
    "build_model",
]
