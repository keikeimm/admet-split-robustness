"""Model registry.

Each entry maps a model name to a factory ``(task, seed) -> BaseModel`` and
records which cached feature matrix the model consumes.

Note: TabPFN was in the original plan as the tabular-foundation-model entry but
is excluded here — CPU inference on the target hardware is minutes per fold,
which is prohibitive at the full grid scale. See docs/motivation.md.
"""

from __future__ import annotations

from src.models.base import BaseModel
from src.models.clm_model import ChemBERTaMLP
from src.models.tree_model import TreeModel

MODEL_NAMES = ("catboost", "xgboost", "chemberta_mlp")

_FACTORIES = {
    "catboost": lambda task, seed: TreeModel(task, seed, backend="catboost"),
    "xgboost": lambda task, seed: TreeModel(task, seed, backend="xgboost"),
    "chemberta_mlp": lambda task, seed: ChemBERTaMLP(task, seed),
}

MODEL_FEATURE_KIND = {
    "catboost": "fingerprint_descriptors",
    "xgboost": "fingerprint_descriptors",
    "chemberta_mlp": "chemberta",
}


def build_model(name: str, task: str, seed: int = 0) -> BaseModel:
    if name not in _FACTORIES:
        raise KeyError(f"unknown model {name!r}; known: {MODEL_NAMES}")
    return _FACTORIES[name](task, seed)


__all__ = ["MODEL_FEATURE_KIND", "MODEL_NAMES", "BaseModel", "build_model"]
