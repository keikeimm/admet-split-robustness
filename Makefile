# One-command reproduction: raw TDC data -> tables and figures.
# Every step is deterministic (fixed seeds); intermediate artefacts are cached
# under data/processed/ and results/, so re-running only redoes what changed.

.PHONY: reproduce splits features evaluate analysis test check clean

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

check:
	uv run python -m experiments.check_splits
	uv run python -m experiments.check_features

test:
	uv run pytest

clean:
	rm -rf data/processed/* results/raw_metrics/* results/analysis/* results/figures/*
