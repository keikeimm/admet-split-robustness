"""TabPFN — a tabular foundation model used with zero hyperparameter tuning.

**Needs the optional extra** (``uv sync --extra tabpfn``) and is run as a
separate step (``make tabpfn`` / ``experiments/run_tabpfn.py``); ``src.analysis``
then merges any TabPFN cells found in ``results/raw_metrics/``.

Two registry entries:

  * ``tabpfn``          — on the ECFP4 + descriptor matrix (~1234 features), so a
    PCA to 100 components is prepended (fit on the training fold only).
  * ``tabpfn_chemberta`` — on the frozen ChemBERTa embeddings (384 features,
    already under TabPFN's <=500 target), so no PCA. This tests the
    "TabPFN + a good molecular representation" claim of Ben Hicham et al. (2026).

Both cap the training context at 1000 rows (a seeded subsample when a fold is
larger) — TabPFN's intended small-data regime — and use ``n_estimators=1`` to
keep CPU inference near two minutes per fold instead of ten.
"""

from __future__ import annotations

import numpy as np

from src.models.base import BaseModel

PCA_COMPONENTS = 100
MAX_TRAIN_CONTEXT = 1000


class TabPFNModel(BaseModel):
    def __init__(
        self,
        task: str,
        seed: int = 0,
        feature_kind: str = "fingerprint_descriptors",
        pca_components: int = PCA_COMPONENTS,
        max_train_context: int = MAX_TRAIN_CONTEXT,
    ):
        super().__init__(task, seed)
        self.feature_kind = feature_kind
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
        from sklearn.preprocessing import StandardScaler

        self._scaler = StandardScaler().fit(X)
        xs = self._scaler.transform(X)
        if xs.shape[1] > self.pca_components:  # only when it would exceed TabPFN's target
            from sklearn.decomposition import PCA

            n_comp = min(self.pca_components, xs.shape[0], xs.shape[1])
            self._pca = PCA(n_components=n_comp, random_state=self.seed).fit(xs)
            return self._pca.transform(xs)
        return xs

    def _transform(self, X):
        xs = self._scaler.transform(X)
        return self._pca.transform(xs) if self._pca is not None else xs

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
