"""Feature extraction.

Two feature representations, both computed once on the deduplicated endpoint and
cached by ``build_features.py``:

  - :func:`get_fingerprint_descriptors` — 1024-bit ECFP4 concatenated with the
    full RDKit descriptor block (~210 values). Shared by the tree models
    (CatBoost / XGBoost) and TabPFN.
  - :func:`get_chemberta_embeddings` — frozen ``DeepChem/ChemBERTa-77M-MLM``
    embeddings (mean pooling over tokens), no fine-tuning, CPU only.

Both functions take a list of SMILES and return a dense ``float32`` array whose
row order matches the input. Rows for unparseable SMILES are filled with zeros.
"""

from __future__ import annotations

import os
from collections.abc import Sequence

import numpy as np

ECFP_RADIUS = 2
ECFP_BITS = 1024

CHEMBERTA_MODEL = "DeepChem/ChemBERTa-77M-MLM"
CHEMBERTA_MAX_LEN = 256
CHEMBERTA_BATCH = 32


# --------------------------------------------------------------------------- #
# fingerprint + descriptor block
# --------------------------------------------------------------------------- #
def _descriptor_names() -> list[str]:
    from rdkit.Chem import Descriptors

    return [name for name, _ in Descriptors._descList]


def feature_names(n_bits: int = ECFP_BITS) -> list[str]:
    """Column names for :func:`get_fingerprint_descriptors` output."""
    return [f"ecfp_{i}" for i in range(n_bits)] + _descriptor_names()


def get_fingerprint_descriptors(
    smiles: Sequence[str],
    *,
    n_bits: int = ECFP_BITS,
    radius: int = ECFP_RADIUS,
) -> np.ndarray:
    """``(len(smiles), n_bits + n_descriptors)`` float32 array.

    Non-finite descriptor values (e.g. Ipc overflow) and rows for unparseable
    SMILES are set to 0.0, so the matrix is safe to hand to models that cannot
    ingest NaN (TabPFN). Downstream models are expected to standardise.
    """
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdFingerprintGenerator

    gen = rdFingerprintGenerator.GetMorganGenerator(radius=radius, fpSize=n_bits)
    names = _descriptor_names()
    x = np.zeros((len(smiles), n_bits + len(names)), dtype=np.float64)

    for i, smi in enumerate(smiles):
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            continue
        x[i, :n_bits] = gen.GetFingerprintAsNumPy(mol)
        d = Descriptors.CalcMolDescriptors(mol, missingVal=np.nan)
        x[i, n_bits:] = [d.get(k, np.nan) for k in names]

    # Clean AFTER the float32 cast: descriptors like Ipc can be finite in
    # float64 but overflow float32 to +/-inf.
    x = x.astype(np.float32)
    x[~np.isfinite(x)] = 0.0
    return x


# --------------------------------------------------------------------------- #
# frozen ChemBERTa embeddings
# --------------------------------------------------------------------------- #
def get_chemberta_embeddings(
    smiles: Sequence[str],
    *,
    model_name: str = CHEMBERTA_MODEL,
    batch_size: int = CHEMBERTA_BATCH,
    max_length: int = CHEMBERTA_MAX_LEN,
    pooling: str = "mean",
) -> np.ndarray:
    """``(len(smiles), hidden_size)`` float32 array of frozen ChemBERTa embeddings.

    ``pooling`` is ``"mean"`` (attention-masked mean over tokens) or ``"cls"``.
    Runs strictly on CPU. Long SMILES are truncated at ``max_length`` tokens.
    """
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    import torch
    from transformers import AutoModel, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    model.eval().to("cpu")

    chunks: list[np.ndarray] = []
    with torch.no_grad():
        for start in range(0, len(smiles), batch_size):
            batch = list(smiles[start : start + batch_size])
            enc = tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=max_length,
                return_tensors="pt",
            )
            hidden = model(**enc).last_hidden_state  # (B, T, H)
            if pooling == "cls":
                vec = hidden[:, 0]
            elif pooling == "mean":
                mask = enc["attention_mask"].unsqueeze(-1).to(hidden.dtype)
                vec = (hidden * mask).sum(1) / mask.sum(1).clamp(min=1.0)
            else:
                raise ValueError(f"unknown pooling {pooling!r}")
            chunks.append(vec.numpy())

    return np.vstack(chunks).astype(np.float32)
