"""Chemical-language-model representation + a small MLP head.

Input is the frozen ChemBERTa embedding (``src.features.get_chemberta_embeddings``),
never the fingerprint matrix. A 2-hidden-layer MLP is trained on top; the
transformer itself is not fine-tuned. CPU only.
"""

from __future__ import annotations

import numpy as np

from src.models.base import BaseModel

HIDDEN = (256, 128)
MAX_EPOCHS = 300
PATIENCE = 25
BATCH_SIZE = 64
LR = 1e-3
WEIGHT_DECAY = 1e-5
DROPOUT = 0.2


class ChemBERTaMLP(BaseModel):
    feature_kind = "chemberta"

    def __init__(self, task: str, seed: int = 0):
        super().__init__(task, seed)
        self._net = None
        self._x_scaler = None
        self._y_mean = 0.0
        self._y_std = 1.0

    def _build_net(self, in_dim: int):
        from torch import nn

        layers: list[nn.Module] = []
        prev = in_dim
        for h in HIDDEN:
            layers += [nn.Linear(prev, h), nn.ReLU(), nn.Dropout(DROPOUT)]
            prev = h
        layers.append(nn.Linear(prev, 1))
        return nn.Sequential(*layers)

    def fit(self, X, y, X_valid=None, y_valid=None) -> ChemBERTaMLP:
        import torch
        from sklearn.preprocessing import StandardScaler
        from torch.utils.data import DataLoader, TensorDataset

        torch.manual_seed(self.seed)
        g = torch.Generator().manual_seed(self.seed)

        X = np.asarray(X, dtype=np.float32)
        y = np.asarray(y, dtype=np.float32)
        self._x_scaler = StandardScaler().fit(X)
        if self.task == "regression":
            self._y_mean, self._y_std = float(y.mean()), float(y.std() or 1.0)

        if X_valid is None or y_valid is None:
            X_valid, y_valid = X, y  # degenerate; keeps the loop simple
        X_valid = np.asarray(X_valid, dtype=np.float32)
        y_valid = np.asarray(y_valid, dtype=np.float32)

        xt = torch.from_numpy(self._x_scaler.transform(X))
        yt = torch.from_numpy(self._encode_y(y)).unsqueeze(1)
        xv = torch.from_numpy(self._x_scaler.transform(X_valid))
        yv = torch.from_numpy(self._encode_y(y_valid)).unsqueeze(1)

        self._net = self._build_net(X.shape[1])
        opt = torch.optim.Adam(self._net.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
        loss_fn = torch.nn.BCEWithLogitsLoss() if self.task == "classification" else torch.nn.MSELoss()
        loader = DataLoader(TensorDataset(xt, yt), batch_size=BATCH_SIZE, shuffle=True, generator=g)

        best_val, best_state, bad = float("inf"), None, 0
        for _ in range(MAX_EPOCHS):
            self._net.train()
            for xb, yb in loader:
                opt.zero_grad()
                loss_fn(self._net(xb), yb).backward()
                opt.step()

            self._net.eval()
            with torch.no_grad():
                val = float(loss_fn(self._net(xv), yv))
            if val < best_val - 1e-5:
                best_val, best_state, bad = val, {k: v.clone() for k, v in self._net.state_dict().items()}, 0
            else:
                bad += 1
                if bad >= PATIENCE:
                    break
        if best_state is not None:
            self._net.load_state_dict(best_state)
        return self

    def _encode_y(self, y: np.ndarray) -> np.ndarray:
        if self.task == "regression":
            return (y - self._y_mean) / self._y_std
        return y

    def predict(self, X) -> np.ndarray:
        import torch

        self._net.eval()
        xt = torch.from_numpy(self._x_scaler.transform(np.asarray(X, dtype=np.float32)))
        with torch.no_grad():
            out = self._net(xt).reshape(-1).numpy()
        if self.task == "classification":
            p = 1.0 / (1.0 + np.exp(-out))
        else:
            p = out * self._y_std + self._y_mean
        return self._check_1d_prob(p, xt.shape[0])
