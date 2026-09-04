"""TabPFN — a tabular foundation model used with zero hyperparameter tuning.

**Optional.** Not in the default grid: CPU inference on the target hardware is
minutes per fold. Install with ``uv sync --extra tabpfn`` and run separately via
``experiments/run_tabpfn.py`` (e.g. on a faster / GPU machine), then re-run
``src.analysis`` — it picks up any TabPFN cells found in ``results/raw_metrics/``.

Two fixed adaptations, identical for every split so they cannot interact with the
difficulty sweep:

  * PCA to 100 components (TabPFN v2 targets <=500 features; the
    fingerprint+descriptor matrix has ~1234). Fit on the training fold only.
  * The training context is capped at 1000 rows (a seeded random subsample when a
    fold is larger) — TabPFN's intended small-data regime, and it keeps CPU
    inference near a minute per fold instead of several.
"""

from __future__ import annotations

import numpy as np

from src.models.base import BaseModel

PCA_COMPONENTS = 100
MAX_TRAIN_CONTEXT = 1000


class TabPFNModel(BaseModel):
    feature_kind = "fingerprint_descriptors"

    def __init__(
        self,
        task: str,
        seed: int = 0,
        pca_components: int = PCA_COMPONENTS,
        max_train_context: int = MAX_TRAIN_CONTEXT,
    ):
        super().__init__(task, seed)
        self.pca_components = pca_components
        self.max_train_context = max_train_context
        self._pca = None
        self._scaler = None
        self._model = None

    def _make_model(self):
        try:
            from tabpfn import TabPFNClassifier, TabPFNRegressor
        except ModuleNotFoundError as exc:  # pragma: no cover - guard
            raise ModuleNotFoundError(
                "TabPFN is an optional dependency; install it with "
                "`uv sync --extra tabpfn`."
            ) from exc

        # n_estimators=1: TabPFN's default 4-way preprocessing ensemble is ~4x
        # the cost; the study needs a fixed, untuned TabPFN, not a tuned one.
        kw = {
            "device": "cpu",
            "random_state": self.seed,
            "ignore_pretraining_limits": True,
            "n_estimators": 1,
        }
        return TabPFNClassifier(**kw) if self.task == "classification" else TabPFNRegressor(**kw)

    def _transform_fit(self, X):
        from sklearn.decomposition import PCA
        from sklearn.preprocessing import StandardScaler

        self._scaler = StandardScaler().fit(X)
        xs = self._scaler.transform(X)
        n_comp = min(self.pca_components, xs.shape[0], xs.shape[1])
        self._pca = PCA(n_components=n_comp, random_state=self.seed).fit(xs)
        return self._pca.transform(xs)

    def _transform(self, X):
        return self._pca.transform(self._scaler.transform(X))

    def fit(self, X, y, X_valid=None, y_valid=None) -> TabPFNModel:
        # TabPFN has no trainable parameters, so the validation fold is unused.
        X = np.asarray(X, dtype=np.float32)
        y = np.asarray(y, dtype=float)

        if len(X) > self.max_train_context:
            keep = np.random.default_rng(self.seed).choice(
                len(X), size=self.max_train_context, replace=False
            )
            X, y = X[keep], y[keep]

        xt = self._transform_fit(X)
        self._model = self._make_model()
        self._model.fit(xt, y)
        return self

    def predict(self, X) -> np.ndarray:
        xt = self._transform(np.asarray(X, dtype=np.float32))
        if self.task == "classification":
            p = self._model.predict_proba(xt)[:, 1]
        else:
            p = self._model.predict(xt)
        return self._check_1d_prob(p, xt.shape[0])
