"""Run the optional TabPFN cells of the grid.

    uv sync --extra tabpfn
    uv run python -m experiments.run_tabpfn                    # all splits x endpoints x seeds
    uv run python -m experiments.run_tabpfn --endpoint BBB_Martins --seed 0

TabPFN is excluded from the default grid because CPU inference is minutes per
fold. This runs just the ``tabpfn`` model — ideally on a faster / GPU machine —
and writes into the same ``results/raw_metrics/`` as ``src.evaluate``, so a
subsequent ``python -m src.analysis`` picks the cells up automatically
(``src/analysis.py`` already knows the ``tabpfn`` -> "tabular foundation model"
family and colour).

This is a thin wrapper around ``src.evaluate`` with ``--model tabpfn``.
"""

from __future__ import annotations

import sys

from src.evaluate import main

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "--model", "tabpfn", *sys.argv[1:]]
    main()
