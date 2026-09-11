"""Run the optional TabPFN cells of the grid (anchor endpoints only).

    uv sync --extra tabpfn
    uv run python -m experiments.run_tabpfn                 # both variants, 2 anchor endpoints
    uv run python -m experiments.run_tabpfn --model tabpfn  # just the fingerprint variant
    uv run python -m experiments.run_tabpfn --endpoint BBB_Martins --seed 0

Both TabPFN variants are excluded from the default grid because CPU inference is
minutes per fold (~3.7 h per 80-cell sub-grid). They run on the 2 anchor
endpoints only -- enough to test the "TabPFN beats trees" literature without a
5x cost blow-up over the 8-endpoint panel -- and, for the same compute-cost
reason, stay scoped to ``TABPFN_METHODS`` (the original structural and property
axes) rather than every axis in ``SPLIT_METHODS``; pass ``--method`` explicitly
to override. Output goes into the same ``results/raw_metrics/`` as
``src.evaluate``; a subsequent ``python -m src.analysis`` picks the cells up
(``tabpfn_addendum`` reports them separately).

Thin wrapper around ``src.evaluate``.
"""

from __future__ import annotations

import sys

from src.evaluate import main
from src.splits import TABPFN_METHODS

ANCHOR_ENDPOINTS = ["BBB_Martins", "Clearance_Hepatocyte_AZ"]

if __name__ == "__main__":
    args = sys.argv[1:]
    if not any(a == "--model" for a in args):
        args = ["--model", "tabpfn", "--model", "tabpfn_chemberta", *args]
    if not any(a == "--endpoint" for a in args):
        for ep in ANCHOR_ENDPOINTS:
            args = ["--endpoint", ep, *args]
    if not any(a == "--method" for a in args):
        for me in TABPFN_METHODS:
            args = ["--method", me, *args]
    sys.argv = [sys.argv[0], *args]
    main()
