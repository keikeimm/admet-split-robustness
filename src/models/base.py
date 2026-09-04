"""Common model interface.

Every model in this package is a thin wrapper with the same contract:

    model = SomeModel(task="classification", seed=0)
    model.fit(X_train, y_train, X_valid, y_valid)   # valid may be omitted
    p = model.predict(X_test)                        # 1-D float array

``predict`` returns P(y = 1) for classification and the predicted value for
regression. Wrappers must be deterministic given ``seed`` and must never look at
anything but their ``fit`` arguments.
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod

import numpy as np

TASKS = ("classification", "regression")


def seed_everything(seed: int) -> None:
    """Seed Python, NumPy and (if importable) torch RNGs."""
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
        torch.use_deterministic_algorithms(True, warn_only=True)
    except ModuleNotFoundError:
        pass


class BaseModel(ABC):
    #: which cached feature matrix this model consumes
    feature_kind: str = "fingerprint_descriptors"

    def __init__(self, task: str, seed: int = 0):
        if task not in TASKS:
            raise ValueError(f"task must be one of {TASKS}, got {task!r}")
        self.task = task
        self.seed = seed
        seed_everything(seed)

    @abstractmethod
    def fit(self, X, y, X_valid=None, y_valid=None) -> BaseModel: ...

    @abstractmethod
    def predict(self, X) -> np.ndarray: ...

    def _check_1d_prob(self, p: np.ndarray, n: int) -> np.ndarray:
        p = np.asarray(p, dtype=float).reshape(-1)
        if p.shape[0] != n:
            raise ValueError(f"expected {n} predictions, got {p.shape[0]}")
        if self.task == "classification" and (p.min() < 0 or p.max() > 1):
            raise ValueError("classification predictions must be probabilities in [0, 1]")
        return p
