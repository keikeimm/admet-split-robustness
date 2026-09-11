"""Validate the generated splits.

    python -m experiments.check_splits

Run after `python -m src.build_splits`. Checks two properties the study relies
on, and exits non-zero if either fails:

  (a) every split has sensible train/valid/test sizes (~70/10/20), with full
      coverage and no train/valid/test overlap;
  (b) the difficulty metric (1 - median nearest-neighbour Tanimoto) increases as
      the cluster threshold tightens: cluster_0.8 < cluster_0.6 < cluster_0.4.

Prints a per-endpoint summary table.
"""

from __future__ import annotations

import json
import sys
from itertools import pairwise
from pathlib import Path

import pandas as pd

from src.data_loading import ENDPOINTS

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"
# each sweep should get harder (higher difficulty) left -> right
SWEEPS = {
    "cluster": ["cluster_0.8", "cluster_0.6", "cluster_0.4"],
    "property": ["property_0.6", "property_0.4", "property_0.25"],
    "chemspace": ["chemspace_0.6", "chemspace_0.4", "chemspace_0.25"],
}


def _check_sizes(endpoint: str) -> list[str]:
    problems = []
    for f in sorted((PROCESSED / endpoint / "splits").glob("*.json")):
        s = json.loads(f.read_text())
        n = s["n_total"]
        tr, va, te = s["n_train"], s["n_valid"], s["n_test"]
        idx = set(s["train"]) | set(s["valid"]) | set(s["test"])
        if tr + va + te != n:
            problems.append(f"{f.name}: sizes sum {tr + va + te} != {n}")
        if len(idx) != n:
            problems.append(f"{f.name}: coverage/overlap ({len(idx)} unique of {n})")
        if not (0.6 <= tr / n <= 0.8 and 0.05 <= va / n <= 0.15 and 0.12 <= te / n <= 0.28):
            problems.append(f"{f.name}: fractions off {tr / n:.2f}/{va / n:.2f}/{te / n:.2f}")
    return problems


def main() -> int:
    ok = True
    for endpoint in ENDPOINTS:
        table = pd.read_csv(PROCESSED / endpoint / "split_difficulty.csv")
        by_method = table.groupby("method", sort=False)["difficulty"].mean()

        print(f"\n=== {endpoint} ===")
        print(by_method.round(3).to_string())

        size_problems = _check_sizes(endpoint)
        for p in size_problems:
            print(f"  [FAIL] {p}")
        ok &= not size_problems

        for name, order in SWEEPS.items():
            diffs = [by_method[mm] for mm in order]
            monotonic = all(a < b for a, b in pairwise(diffs))
            print(f"  {name:8s} sweep {[round(d, 3) for d in diffs]} "
                  f"-> {'monotonic increasing OK' if monotonic else '[FAIL] not monotonic'}")
            ok &= monotonic

    print("\n" + ("ALL CHECKS PASSED" if ok else "CHECKS FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
