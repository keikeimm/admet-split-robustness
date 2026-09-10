"""Gradient-boosted decision trees (CatBoost, XGBoost, or LightGBM).

These are the models reported to top the TDC ADMET leaderboard, so they are the
reference this study checks for ranking stability.

Hyperparameters are left at sensible defaults with only light, fixed settings
(depth 6, 500 rounds, early stopping on the validation set). Deliberately no
per-split tuning: the study compares how rankings move with split difficulty,
not peak accuracy, and tuning each split separately would confound that.

The one exception is the ``catboost_tuned`` registry entry, which passes a
``params`` override tuned once on each endpoint's *scaffold* split (seed 0) and
then frozen for the whole difficulty sweep -- see ``experiments/tune_catboost.py``.
It exists to check that "the trees crash on hard splits" is not merely an
artefact of untuned defaults.
"""

from __future__ import annotations

import numpy as np

from src.models.base import BaseModel

_COMMON = {"depth": 6, "n_estimators": 500, "learning_rate": 0.1, "early_stopping_rounds": 50}
_BACKENDS = ("catboost", "xgboost", "lightgbm")


class TreeModel(BaseModel):
    feature_kind = "fingerprint_descriptors"

    def __init__(
        self,
        task: str,
        seed: int = 0,
        backend: str = "catboost",
        params: dict | None = None,
    ):
        super().__init__(task, seed)
        if backend not in _BACKENDS:
            raise ValueError(f"backend must be one of {_BACKENDS}, got {backend!r}")
        self.backend = backend
        # optional hyperparameter overrides (used by the tuned CatBoost baseline);
        # merged on top of the fixed defaults at construction time.
        self.params = dict(params or {})
        self._model = None

    # -- construction -------------------------------------------------------- #
    def _make_catboost(self):
        from catboost import CatBoostClassifier, CatBoostRegressor

        cls = CatBoostClassifier if self.task == "classification" else CatBoostRegressor
        kw = dict(
            depth=_COMMON["depth"],
            iterations=_COMMON["n_estimators"],
            learning_rate=_COMMON["learning_rate"],
            random_seed=self.seed,
            thread_count=-1,
            verbose=False,
            allow_writing_files=False,
        )
        kw.update(self.params)  # tuned overrides (depth / learning_rate / l2_leaf_reg / ...)
        return cls(**kw)

    def _make_xgboost(self):
        from xgboost import XGBClassifier, XGBRegressor

        cls = XGBClassifier if self.task == "classification" else XGBRegressor
        return cls(
            max_depth=_COMMON["depth"],
            n_estimators=_COMMON["n_estimators"],
            learning_rate=_COMMON["learning_rate"],
            tree_method="hist",
            n_jobs=-1,
            random_state=self.seed,
            early_stopping_rounds=_COMMON["early_stopping_rounds"],
            eval_metric="logloss" if self.task == "classification" else "rmse",
        )

    def _make_lightgbm(self):
        from lightgbm import LGBMClassifier, LGBMRegressor

        cls = LGBMClassifier if self.task == "classification" else LGBMRegressor
        return cls(
            max_depth=_COMMON["depth"],
            num_leaves=2 ** _COMMON["depth"] - 1,
            n_estimators=_COMMON["n_estimators"],
            learning_rate=_COMMON["learning_rate"],
            n_jobs=-1,
            random_state=self.seed,
            verbosity=-1,
        )

    # -- interface --------------------------------------------------------- #
    def fit(self, X, y, X_valid=None, y_valid=None) -> TreeModel:
        X = np.asarray(X, dtype=np.float32)
        y = np.asarray(y, dtype=float)
        has_valid = X_valid is not None and y_valid is not None
        xv = np.asarray(X_valid, dtype=np.float32) if has_valid else None
        yv = np.asarray(y_valid, dtype=float) if has_valid else None
        eval_set = [(xv, yv)] if has_valid else None

        if self.backend == "catboost":
            self._model = self._make_catboost()
            self._model.fit(X, y, eval_set=eval_set, use_best_model=has_valid)

        elif self.backend == "xgboost":
            self._model = self._make_xgboost()
            if has_valid:
                self._model.fit(X, y, eval_set=eval_set, verbose=False)
            else:
                # XGBoost needs an eval set for early stopping; fall back to a
                # fixed round count when no validation data is supplied.
                self._model.set_params(early_stopping_rounds=None)
                self._model.fit(X, y, verbose=False)

        else:  # lightgbm
            from lightgbm import early_stopping, log_evaluation

            self._model = self._make_lightgbm()
            kw = {}
            if has_valid:
                kw = {
                    "eval_X": xv,
                    "eval_y": yv,
                    "callbacks": [
                        early_stopping(_COMMON["early_stopping_rounds"], verbose=False),
                        log_evaluation(0),
                    ],
                }
            self._model.fit(X, y, **kw)
        return self

    def predict(self, X) -> np.ndarray:
        X = np.asarray(X, dtype=np.float32)
        if self.task == "classification":
            p = self._model.predict_proba(X)[:, 1]
        else:
            p = self._model.predict(X)
        return self._check_1d_prob(p, X.shape[0])
