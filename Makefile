# One-command reproduction: raw TDC data -> tables and figures.
# Every step is deterministic (fixed seeds); intermediate artefacts are cached
# under data/processed/ and results/, so re-running only redoes what changed.
#
# `make reproduce` regenerates the 8-model grid (640 cells, ~30 min).
# The committed results also include TabPFN: for the full 9-model set run
#   uv sync --extra tabpfn && make tabpfn && make analysis   (adds ~3.7 h)

.PHONY: reproduce splits features evaluate analysis tabpfn test check paper clean

reproduce: analysis

splits:
	uv run python -m src.build_splits
	uv run python -m experiments.check_splits

features: splits
	uv run python -m src.build_features
	uv run python -m experiments.check_features

evaluate: features
	uv run python -m src.evaluate

analysis: evaluate
	uv run python -m src.analysis

# optional: the TabPFN cells (needs `uv sync --extra tabpfn`); re-run analysis after
tabpfn: features
	uv run python -m experiments.run_tabpfn

check:
	uv run python -m experiments.check_splits
	uv run python -m experiments.check_features

test:
	uv run pytest

# build both manuscript PDFs (needs a TeX Live install with luatex + lang-japanese)
paper:
	cd paper && lualatex -interaction=nonstopmode main-ja && bibtex main-ja && \
	  lualatex -interaction=nonstopmode main-ja && lualatex -interaction=nonstopmode main-ja
	cd paper && pdflatex -interaction=nonstopmode main && bibtex main && \
	  pdflatex -interaction=nonstopmode main && pdflatex -interaction=nonstopmode main

clean:
	rm -rf data/processed/* results/raw_metrics/* results/analysis/* results/figures/*
