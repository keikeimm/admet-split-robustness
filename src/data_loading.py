"""PyTDC data retrieval + deduplication.

Loads the two benchmark endpoints used in this study:

  - classification: BBB_Martins             (blood-brain barrier, binary, AUROC)
  - regression:     Clearance_Hepatocyte_AZ (hepatocyte clearance, Spearman)

We deliberately pin ``PyTDC==0.4.1`` (see pyproject.toml): it is the version
used by the TDC ADMET leaderboard papers, and unlike >=0.4.3 it does not drag
in the single-cell genomics stack (``tiledbsoma`` etc.) that has no aarch64
wheels.  Raw TSVs are cached by TDC under ``data/raw/``.

Deduplication policy (fixed for the paper)
-----------------------------------------
TDC ships both endpoints with duplicate structures:

  * Clearance_Hepatocyte_AZ has ~190 replicate measurements (identical SMILES,
    different assay value).
  * BBB_Martins has a handful of name collisions where one drug name maps to two
    unrelated structures (a TDC data-entry error).

We canonicalise every SMILES with RDKit and collapse exact structural
duplicates:

  * regression  -> label = median over replicates
  * classification -> label = majority vote; molecules with a tied vote are
    dropped

Distinct structures that merely share a drug name stay as separate rows.  This
removes the train/test leakage that random and cluster splits would otherwise
suffer, at the cost of a small deviation from the raw leaderboard set (logged
by :func:`dedup_report`).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"


@dataclass(frozen=True)
class Endpoint:
    """Static description of a benchmark endpoint."""

    name: str
    task: str  # "classification" | "regression"
    metric: str  # primary metric name, matching src/evaluate.py
    tdc_group: str = "ADME"  # TDC single_pred group: "ADME" or "Tox"
    log10_y: bool = False  # log10-transform the (positive) label before use


# Two "anchor" endpoints carried from the start of the study, plus a wider panel
# added to turn the n=2 observation into a pattern (see docs/results.md, "A").
# The regression endpoints spanning >4 orders of magnitude (VDss, Half_Life) are
# log10-transformed: this leaves the rank-based primary metric (Spearman) exactly
# unchanged but keeps model training and the raw-scale metrics (RMSE/MAE, now in
# log10 units) well-behaved. Clearance_Microsome_AZ shares Clearance_Hepatocyte's
# ~0-150 mL/min/kg scale and is left untransformed for consistency with it.
ENDPOINTS: dict[str, Endpoint] = {
    # classification (ROC-AUC)
    "BBB_Martins": Endpoint("BBB_Martins", "classification", "roc_auc"),
    "HIA_Hou": Endpoint("HIA_Hou", "classification", "roc_auc"),
    "Pgp_Broccatelli": Endpoint("Pgp_Broccatelli", "classification", "roc_auc"),
    "hERG": Endpoint("hERG", "classification", "roc_auc", tdc_group="Tox"),
    # regression (Spearman)
    "Clearance_Hepatocyte_AZ": Endpoint("Clearance_Hepatocyte_AZ", "regression", "spearman"),
    "Clearance_Microsome_AZ": Endpoint("Clearance_Microsome_AZ", "regression", "spearman"),
    "VDss_Lombardo": Endpoint("VDss_Lombardo", "regression", "spearman", log10_y=True),
    "Half_Life_Obach": Endpoint("Half_Life_Obach", "regression", "spearman", log10_y=True),
}


# --------------------------------------------------------------------------- #
# raw TDC access
# --------------------------------------------------------------------------- #
def _tdc_obj(name: str, path: str | Path = RAW_DIR):
    """Return the TDC ``ADME`` / ``Tox`` object for ``name``, downloading on
    first use. The group is looked up from :data:`ENDPOINTS` (default ``ADME``)."""
    group = ENDPOINTS[name].tdc_group if name in ENDPOINTS else "ADME"
    Path(path).mkdir(parents=True, exist_ok=True)
    if group == "Tox":
        from tdc.single_pred import Tox

        return Tox(name=name, path=str(path))
    from tdc.single_pred import ADME

    return ADME(name=name, path=str(path))


def _canonical(smiles: str) -> str | None:
    from rdkit import Chem

    mol = Chem.MolFromSmiles(smiles)
    return None if mol is None else Chem.MolToSmiles(mol)


@cache
def _load_raw(name: str, path: str = str(RAW_DIR)) -> pd.DataFrame:
    """Raw TDC rows with an added ``canonical`` column (``None`` if unparseable)."""
    df = _tdc_obj(name, path).get_data()
    df = df.rename(columns={"Drug_ID": "drug_id", "Drug": "smiles", "Y": "y"})
    df = df[["drug_id", "smiles", "y"]].reset_index(drop=True)
    df["y"] = df["y"].astype(float)
    df["canonical"] = df["smiles"].map(_canonical)
    return df


# --------------------------------------------------------------------------- #
# deduplicated view
# --------------------------------------------------------------------------- #
@cache
def load_endpoint(name: str, path: str = str(RAW_DIR)) -> pd.DataFrame:
    """Load one endpoint, deduplicated on canonical SMILES.

    Returns a dataframe with a 0..N-1 RangeIndex whose position is the
    canonical molecule index used everywhere downstream (splits, cached
    features, predictions):

        drug_id      : str    representative TDC identifier
        smiles       : str    canonical SMILES (RDKit)
        y            : float  aggregated label
        n_replicates : int    number of raw rows collapsed into this one
    """
    if name not in ENDPOINTS:
        raise KeyError(f"unknown endpoint {name!r}; known: {sorted(ENDPOINTS)}")

    ep = ENDPOINTS[name]
    task = ep.task
    raw = _load_raw(name, path)
    raw = raw[raw["canonical"].notna()]

    rows = []
    for canon, grp in raw.groupby("canonical", sort=True):
        if task == "regression":
            y = float(np.median(grp["y"]))
        else:
            mean = grp["y"].mean()
            if mean == 0.5:  # tied vote -> drop
                continue
            y = float(round(mean))
        rows.append(
            {
                "drug_id": grp["drug_id"].iloc[0],
                "smiles": canon,
                "y": y,
                "n_replicates": len(grp),
            }
        )

    out = pd.DataFrame(rows).reset_index(drop=True)
    if ep.log10_y:
        if (out["y"] <= 0).any():
            raise ValueError(f"{name}: log10_y set but non-positive labels present")
        out["y"] = np.log10(out["y"])
    return out


def dedup_report(name: str) -> dict[str, int]:
    """Counts describing what deduplication did to an endpoint."""
    raw = _load_raw(name)
    dedup = load_endpoint(name)
    return {
        "raw_rows": len(raw),
        "unparseable": int(raw["canonical"].isna().sum()),
        "dedup_rows": len(dedup),
        "dropped_tied_labels": len(raw["canonical"].dropna().unique()) - len(dedup),
        "max_replicates": int(dedup["n_replicates"].max()),
    }


# --------------------------------------------------------------------------- #
# TDC's own scaffold split, mapped onto the deduplicated index
# --------------------------------------------------------------------------- #
def tdc_scaffold_indices(
    name: str,
    seed: int,
    frac: tuple[float, float, float] = (0.7, 0.1, 0.2),
    path: str | Path = RAW_DIR,
) -> dict[str, list[int]]:
    """TDC's Bemis-Murcko scaffold split (``method='scaffold'``, one per seed),
    expressed as positional indices into :func:`load_endpoint`.

    TDC splits the *raw* rows; we canonicalise each side and take, for every
    deduplicated molecule, the partition holding the majority of its raw rows
    (ties broken test > valid > train).  Because a molecule and its replicates
    share a scaffold, this is virtually always unanimous.
    """
    dedup = load_endpoint(name, str(path))
    pos_of = {c: i for i, c in enumerate(dedup["smiles"])}

    split = _tdc_obj(name, path).get_split(method="scaffold", seed=seed, frac=list(frac))
    votes: dict[int, list[int]] = {i: [0, 0, 0] for i in range(len(dedup))}
    for k, part in enumerate(("train", "valid", "test")):
        for smi in split[part]["Drug"]:
            canon = _canonical(smi)
            i = pos_of.get(canon)
            if i is not None:
                votes[i][k] += 1

    priority = {"train": 0, "valid": 1, "test": 2}
    out: dict[str, list[int]] = {"train": [], "valid": [], "test": []}
    for i, v in votes.items():
        best = max(("test", "valid", "train"), key=lambda p: (v[priority[p]], priority[p]))
        out[best].append(i)
    return {k: sorted(v) for k, v in out.items()}


if __name__ == "__main__":  # quick manual check
    for ep in ENDPOINTS.values():
        d = load_endpoint(ep.name)
        print(f"{ep.name:26s} n={len(d):5d}  task={ep.task:14s}  {dedup_report(ep.name)}")
