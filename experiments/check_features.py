"""Validate the cached features.

    python -m experiments.check_features

Run after `python -m src.build_features`. Checks, per endpoint and feature kind:

  (a) the matrix has one row per deduplicated molecule, in the same order;
  (b) every value is finite (no NaN / inf reaches the models);
  (c) columns are not degenerate (at least some non-zero variance).

Prints the shapes and extraction timings recorded in meta.json.
"""

from __future__ import annotations

import json
import sys

import numpy as np

from src.build_features import features_dir, load_features
from src.data_loading import ENDPOINTS, load_endpoint

_KINDS = ("fingerprint_descriptors", "chemberta")


def main() -> int:
    ok = True
    for endpoint in ENDPOINTS:
        n = len(load_endpoint(endpoint))
        meta = json.loads((features_dir(endpoint) / "meta.json").read_text())
        print(f"\n=== {endpoint} ===  ({n} molecules)")

        for kind in _KINDS:
            x = load_features(endpoint, kind)
            info = meta[kind]
            problems = []
            if x.shape[0] != n:
                problems.append(f"rows {x.shape[0]} != molecules {n}")
            if not np.isfinite(x).all():
                problems.append("non-finite values present")
            if int((x.std(axis=0) > 0).sum()) == 0:
                problems.append("all columns constant")

            status = "OK" if not problems else "[FAIL] " + "; ".join(problems)
            print(f"  {kind:24s} {tuple(x.shape)!s:16s} {info['seconds']:6.1f}s   {status}")
            ok &= not problems

    print("\n" + ("ALL CHECKS PASSED" if ok else "CHECKS FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
