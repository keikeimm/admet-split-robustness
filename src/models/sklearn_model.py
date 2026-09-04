"""Classic QSAR baselines: Random Forest, SVM (RBF), k-NN, and a linear model.

These are the recurring comparators in molecular-property benchmarking
(MoleculeNet, Jiang et al. 2021, van Tilborg et al. 2022): the study checks
whether the split-difficulty effect on rankings holds across model families, not
just for boosted trees vs a language model.

All consume the ECFP4 + descriptor matrix. SVM, k-NN and the linear model are
scale-sensitive, so they get a StandardScaler fitted on the training fold;
Random Forest does not. Hyperparameters are fixed at light defaults (no
per-split tuning).
"""

from __future__ import annotations

import numpy as np

from src.models.base import BaseModel

_KINDS = ("random_forest", "svm", "knn", "linear")
_SCALED = {"svm", "knn", "linear"}


class SklearnModel(BaseModel):
    feature_kind = "fingerprint_descriptors"

    def __init__(self, task: str, seed: int = 0, kind: str = "random_forest"):
        super().__init__(task, seed)
        if kind not in _KINDS:
            raise ValueError(f"kind must be one of {_KINDS}, got {kind!r}")
        self.kind = kind
        self._scaler = None
        self._model = None

    def _make_estimator(self):
        clf = self.task == "classification"
        if self.kind == "random_forest":
            from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

            cls = RandomForestClassifier if clf else RandomForestRegressor
            return cls(n_estimators=500, n_jobs=-1, random_state=self.seed)

        if self.kind == "svm":
            from sklearn.svm import SVC, SVR

            # probability=False + a sigmoid squash of decision_function: ROC-AUC
            # and Spearman are rank-based, so Platt calibration is unnecessary
            # and its internal CV is skipped.
            return SVC(kernel="rbf", C=1.0, random_state=self.seed) if clf else SVR(kernel="rbf", C=1.0)

        if self.kind == "knn":
            from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor

            cls = KNeighborsClassifier if clf else KNeighborsRegressor
            return cls(n_neighbors=5, weights="uniform", n_jobs=-1)

        from sklearn.linear_model import LogisticRegression, Ridge

        return LogisticRegression(max_iter=2000, random_state=self.seed) if clf else Ridge(alpha=1.0)

    def fit(self, X, y, X_valid=None, y_valid=None) -> SklearnModel:
        # none of these support early stopping, so the validation fold is unused
        X = np.asarray(X, dtype=np.float32)
        y = np.asarray(y, dtype=float)

        if self.kind in _SCALED:
            from sklearn.preprocessing import StandardScaler

            self._scaler = StandardScaler().fit(X)
            X = self._scaler.transform(X)

        self._model = self._make_estimator()
        self._model.fit(X, y)
        return self

    def predict(self, X) -> np.ndarray:
        X = np.asarray(X, dtype=np.float32)
        if self._scaler is not None:
            X = self._scaler.transform(X)

        if self.task == "regression":
            return self._check_1d_prob(self._model.predict(X), X.shape[0])

        if self.kind == "svm":
            p = 1.0 / (1.0 + np.exp(-self._model.decision_function(X)))
        else:
            p = self._model.predict_proba(X)[:, 1]
        return self._check_1d_prob(p, X.shape[0])
