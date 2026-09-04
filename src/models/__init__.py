"""Model registry.

Each entry maps a model name to a factory ``(task, seed) -> BaseModel`` and
records which cached feature matrix the model consumes.

Two families on the fingerprint+descriptor representation (boosted trees:
catboost / xgboost / lightgbm; classic QSAR baselines: random_forest / svm /
knn / linear) plus a chemical language model used as a frozen feature extractor
(chemberta_mlp). TabPFN was in the original plan but is excluded — CPU inference
on the target hardware is minutes per fold. See docs/motivation.md.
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

# Registered but not in the default grid (needs `uv sync --extra tabpfn`, and CPU
# inference is minutes per fold). Run via experiments/run_tabpfn.py.
OPTIONAL_MODEL_NAMES = ("tabpfn",)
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
    "tabpfn": lambda task, seed: TabPFNModel(task, seed),
}

MODEL_FEATURE_KIND = {name: "fingerprint_descriptors" for name in ALL_MODEL_NAMES}
MODEL_FEATURE_KIND["chemberta_mlp"] = "chemberta"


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
