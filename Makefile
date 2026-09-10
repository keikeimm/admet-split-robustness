# One-command reproduction: raw TDC data -> tables and figures.
# Every step is deterministic (fixed seeds); intermediate artefacts are cached
# under data/processed/ and results/, so re-running only redoes what changed.
#
# `make reproduce` regenerates the default grid: 9 models x 8 splits x 8 endpoints
# x 5 seeds (catboost_tuned uses per-endpoint params from `make tune`).
# The committed results also include the two TabPFN variants (2 primary endpoints
# only): for those run
#   uv sync --extra tabpfn && make tabpfn && make analysis   (adds ~7.5 h)

.PHONY: reproduce splits features tune evaluate analysis tabpfn test check paper clean

reproduce: analysis

splits:
	uv run python -m src.build_splits
	uv run python -m experiments.check_splits

features: splits
	uv run python -m src.build_features
	uv run python -m experiments.check_features

# per-endpoint CatBoost hyperparameters, tuned once on the scaffold split
tune: features
	uv run python -m experiments.tune_catboost

evaluate: tune
	uv run python -m src.evaluate

analysis: evaluate
	uv run python -m src.analysis
	uv run python -m experiments.record_run_metadata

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
