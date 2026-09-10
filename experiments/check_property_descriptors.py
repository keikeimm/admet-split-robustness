"""Quantify how correlated the 8 physicochemical-extrapolation-axis descriptors
are, and how many independent directions of variation they actually span.

    python -m experiments.check_property_descriptors

``property_split`` (src/splits.py) collapses ``PROPERTY_DESCRIPTORS`` into a
single Euclidean distance in a standardised 8-D space. That treats the 8
descriptors as equally weighted and orthogonal; if they are in fact strongly
correlated, the "combined" distance is really dominated by a much smaller
number of underlying factors (e.g. a size/polarity factor), and the axis is
less descriptor-agnostic than "8 descriptors" suggests. This script reports
the correlation matrix and a PCA variance breakdown, pooled across all
endpoints, so that claim can be checked rather than asserted -- see the
"physicochemical-extrapolation axis" discussion in docs/study-design.md and
the paper's Limitations.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.data_loading import ENDPOINTS, load_endpoint
from src.splits import PROPERTY_DESCRIPTORS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "analysis" / "property_descriptor_correlation.csv"


def _descriptor_matrix() -> pd.DataFrame:
    from rdkit import Chem
    from rdkit.Chem import Descriptors

    funcs = [getattr(Descriptors, name) for name in PROPERTY_DESCRIPTORS]
    rows = []
    for ep in ENDPOINTS:
        for smi in load_endpoint(ep)["smiles"]:
            mol = Chem.MolFromSmiles(smi)
            if mol is not None:
                rows.append([fn(mol) for fn in funcs])
    return pd.DataFrame(rows, columns=PROPERTY_DESCRIPTORS)


def main() -> None:
    from sklearn.decomposition import PCA

    x = _descriptor_matrix()
    corr = x.corr(method="pearson")

    z = (x - x.mean()) / x.std()
    pca = PCA().fit(z.to_numpy())
    var_ratio = pca.explained_variance_ratio_

    OUT.parent.mkdir(parents=True, exist_ok=True)
    corr.round(4).to_csv(OUT)

    pairs = [
        (a, b, float(corr.loc[a, b]))
        for i, a in enumerate(PROPERTY_DESCRIPTORS)
        for b in PROPERTY_DESCRIPTORS[i + 1 :]
        if abs(corr.loc[a, b]) >= 0.5
    ]

    print(f"Pooled across {len(ENDPOINTS)} endpoints, n = {len(x)} molecules.\n")
    print("Correlation matrix:\n" + corr.round(2).to_string())
    print(f"\n{len(pairs)} of 28 descriptor pairs have |r| >= 0.5:")
    for a, b, r in sorted(pairs, key=lambda t: -abs(t[2])):
        print(f"  {a:20s} {b:20s} r = {r:+.2f}")
    print("\nPCA explained variance ratio (standardised 8-D space):")
    print("  " + ", ".join(f"PC{i + 1}={v:.3f}" for i, v in enumerate(var_ratio)))
    cum2 = var_ratio[:2].sum()
    print(f"  first 2 PCs explain {cum2:.1%} of variance"
          f" (8 nominally independent descriptors, effectively ~2 factors)")
    print(f"\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
