# admet-split-robustness

Testing whether TDC ADMET leaderboard model rankings stay stable when the
single fixed scaffold split is replaced by splits of continuously varying
difficulty (random → loose cluster → standard scaffold → strict cluster).

- Motivation and background: [`docs/motivation.md`](docs/motivation.md) *(written in Phase 6)*
- Target venue: *Journal of Cheminformatics*
- Compute assumption: **CPU only, no GPU**

## Status

Under construction. See the phase-by-phase build plan in the project instructions.

- [x] Phase 1 — repository scaffold
- [ ] Phase 2 — data loading + split logic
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
│   ├── data_loading.py  # PyTDC data retrieval
│   ├── splits.py        # random / cluster / scaffold splits
│   ├── features.py      # descriptors, fingerprints, ChemBERTa embeddings
│   ├── models/          # tree_model / tabpfn_model / clm_model
│   ├── evaluate.py      # run every model x split x endpoint x seed
│   └── analysis.py      # rank correlation + degradation curves
├── experiments/configs/ # per-experiment hyperparameters / settings (yaml)
└── results/             # raw_metrics/ and figures/
```

## Reproduction

A single-command reproduction script (`make reproduce`) will be added once the
pipeline exists (Phase 4+).
