# admet-split-robustness

Testing whether TDC ADMET leaderboard model rankings stay stable when the
single fixed scaffold split is replaced by splits of continuously varying
difficulty (random → loose cluster → standard scaffold → strict cluster).

- Motivation and background: [`docs/motivation.md`](docs/motivation.md) *(written in Phase 6)*
- Target venue: *Journal of Cheminformatics*
- Compute assumption: **CPU only, no GPU**

## Setup

Dependencies are managed with [uv](https://docs.astral.sh/uv/) and pinned in
`pyproject.toml` / `uv.lock` (Python 3.11, CPU-only `torch` from the PyTorch CPU
wheel index).

```bash
uv sync            # create .venv and install the locked dependency set
uv run python -m src.evaluate --help   # run anything inside the environment
```

## Status

Under construction. See the phase-by-phase build plan in the project instructions.

- [x] Phase 1 — repository scaffold
- [x] Phase 2 — data loading (with dedup) + split logic + difficulty profiling
- [ ] Phase 3 — feature extraction
- [ ] Phase 4 — models, training, evaluation
- [ ] Phase 5 — statistical analysis + figures
- [ ] Phase 6 — `docs/motivation.md`

## Layout

```
admet-split-robustness/
├── data/raw/            # raw datasets downloaded from TDC
├── data/processed/      # split datasets + cached features
├── src/
│   ├── data_loading.py  # PyTDC retrieval + canonical-SMILES dedup
│   ├── splits.py        # random / cluster / scaffold splits + NN-similarity
│   ├── build_splits.py  # generate & cache all splits + difficulty profiles
│   ├── features.py      # descriptors, fingerprints, ChemBERTa embeddings
│   ├── models/          # tree_model / tabpfn_model / clm_model
│   ├── evaluate.py      # run every model x split x endpoint x seed
│   └── analysis.py      # rank correlation + degradation curves
├── experiments/
│   ├── configs/         # per-experiment settings (yaml)
│   └── phase2_check.py  # sanity gate for the Phase-2 splits
└── results/             # raw_metrics/ and figures/
```

### Phase 2 — splits

```bash
uv run python -m src.build_splits      # writes data/processed/<endpoint>/
uv run python -m experiments.phase2_check
```

Endpoints are deduplicated on canonical SMILES (regression: median over
replicate measurements; classification: majority vote, tied labels dropped).
Split difficulty is quantified as `1 - median` of the test-set nearest-neighbour
Tanimoto similarity to the training set; it rises monotonically from `random`
through `cluster_0.8`, `scaffold` / `cluster_0.6`, to `cluster_0.4`.

## Reproduction

A single-command reproduction script (`make reproduce`, wrapping `uv run ...`)
will be added once the pipeline exists (Phase 4+).
