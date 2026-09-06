"""Model registry.

Each entry maps a model name to a factory ``(task, seed) -> BaseModel`` and
records which cached feature matrix the model consumes.

The default grid: boosted trees (catboost / xgboost / lightgbm) and classic QSAR
baselines (random_forest / svm / knn / linear) on the fingerprint+descriptor
matrix, plus a chemical language model as a frozen feature extractor
(chemberta_mlp). TabPFN needs the optional ``tabpfn`` extra and is run as a
separate ~3.7 h step (see docs/related-work.md): ``tabpfn`` runs on the
fingerprint matrix, ``tabpfn_chemberta`` on the ChemBERTa embeddings.
"""

from __future__ import annotations

from src.models.base import BaseModel
from src.models.clm_model import ChemBERTaMLP
from src.models.sklearn_model import SklearnModel
from src.models.tabpfn_model import TabPFNModel
from src.models.tree_model import TreeModel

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
)

# Registered but not in the default grid (needs `uv sync --extra tabpfn`; CPU
# inference is ~2 min per fold). Run via `make tabpfn` / experiments/run_tabpfn.py.
OPTIONAL_MODEL_NAMES = ("tabpfn", "tabpfn_chemberta")
ALL_MODEL_NAMES = MODEL_NAMES + OPTIONAL_MODEL_NAMES

_FACTORIES = {
    "catboost": lambda task, seed: TreeModel(task, seed, backend="catboost"),
    "xgboost": lambda task, seed: TreeModel(task, seed, backend="xgboost"),
    "lightgbm": lambda task, seed: TreeModel(task, seed, backend="lightgbm"),
    "random_forest": lambda task, seed: SklearnModel(task, seed, kind="random_forest"),
    "svm": lambda task, seed: SklearnModel(task, seed, kind="svm"),
    "knn": lambda task, seed: SklearnModel(task, seed, kind="knn"),
    "linear": lambda task, seed: SklearnModel(task, seed, kind="linear"),
    "chemberta_mlp": lambda task, seed: ChemBERTaMLP(task, seed),
    "tabpfn": lambda task, seed: TabPFNModel(task, seed, feature_kind="fingerprint_descriptors"),
    "tabpfn_chemberta": lambda task, seed: TabPFNModel(task, seed, feature_kind="chemberta"),
}

MODEL_FEATURE_KIND = {name: "fingerprint_descriptors" for name in ALL_MODEL_NAMES}
MODEL_FEATURE_KIND["chemberta_mlp"] = "chemberta"
MODEL_FEATURE_KIND["tabpfn_chemberta"] = "chemberta"


def build_model(name: str, task: str, seed: int = 0) -> BaseModel:
    if name not in _FACTORIES:
        raise KeyError(f"unknown model {name!r}; known: {ALL_MODEL_NAMES}")
    return _FACTORIES[name](task, seed)


__all__ = [
    "ALL_MODEL_NAMES",
    "MODEL_FEATURE_KIND",
    "MODEL_NAMES",
    "OPTIONAL_MODEL_NAMES",
    "BaseModel",
    "build_model",
]
