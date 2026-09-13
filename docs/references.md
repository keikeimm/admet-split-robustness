# References

Sources cited in [`motivation.md`](motivation.md). Details verified against the
listed URLs; page/section-level claims marked *(per full text)* are from the
paper body, not the abstract.

---

**[1] Kola, Landis. *Can the pharmaceutical industry reduce attrition
rates?*** Nature Reviews Drug Discovery 3, 711–716 (2004).
DOI 10.1038/nrd1470.

- Classic analysis of why drug candidates fail during development and
  whether/how attrition can be reduced; poor pharmacokinetics and safety are
  identified as leading, and historically under-addressed, causes of
  late-stage failure.
- Supports: the motivating claim that identifying likely ADMET-driven
  failures as early as possible reduces the cost of late-stage attrition
  (motivation §1).

---

**[2] Benchling, *2026 Biotech AI Report*.**
Survey of ~100 biotech / pharma organisations actively using AI in R&D,
conducted November 2025 (North America 70%, Europe 30%; biopharma 59%, biotech
41%). Summarised by IntuitionLabs:
<https://intuitionlabs.ai/articles/ai-enablement-biotech-benchmark-report>

- Adoption by use case: literature review 76%, protein-structure prediction 71%,
  **generative molecular design 42%, biomarker analysis 40%, ADME prediction 29%**.
- Framing: *"Adoption fell sharply in areas requiring messier, harder-to-validate
  data … ADME prediction (29%)."*
- Note: the survey's own category is **ADME** (absorption/distribution/
  metabolism/excretion), not ADMET — it excludes toxicity. Quoted as such
  rather than silently generalised to ADMET.
- Supports: the ~29% ADME adoption figure and the argument that hard-to-validate
  tasks lag in uptake (motivation §1).

---

**[3] Huang, Fu, Gao, Zhao, Roohani, Leskovec, Coley, Xiao, Sun, Zitnik.
*Therapeutics Data Commons: Machine Learning Datasets and Tasks for Drug
Discovery and Development.*** NeurIPS 2021, Datasets and Benchmarks track.
<https://arxiv.org/abs/2102.09548>

- *(per full text, §10.1)* Rationale for scaffold splitting: in drug discovery
  compound structures change continually, so a model must generalise from a known
  compound set to structurally distant unknown drugs; the scaffold split emulates
  that distance. The 7 : 1 : 2 train / valid / test ratio is specified here.
- Supports: the description of the TDC standard split and its stated rationale
  (motivation §1); the 70/10/20 fraction used throughout this study.

---

**[4] Bemis, Murcko. *The Properties of Known Drugs. 1. Molecular
Frameworks.*** J. Med. Chem. 39(15), 2887–2893 (1996). DOI 10.1021/jm9602928.

- The original paper defining a molecule's "scaffold" as its ring systems and
  the linkers connecting them (side chains removed) — the framework TDC's
  scaffold split assigns molecules to groups by.
- Supports: naming the specific structural definition ("Bemis–Murcko
  scaffold") behind TDC's standard split (motivation §1).

---

**[5] Guo, Hernández-Hernández, Ballester (Imperial College London).
*UMAP-based clustering split for rigorous evaluation of AI models for virtual
screening on cancer cell lines.*** Journal of Cheminformatics 17, 94 (2025).
DOI 10.1186/s13321-025-01039-8. (Peer-reviewed, expanded version of the
arXiv:2406.00873 preprint this study previously cited: 4 model classes instead
of 3, 5 seeds and 7-fold CV instead of 1, 8400 models trained in total.)

- Scaffold splits inflate virtual-screening performance estimates because
  molecules with *different* scaffolds are often structurally similar, so
  train / test similarity stays unrealistically high. Proposes UMAP-based
  clustering as a more realistic, continuous alternative.
- Supports: limitation ① — a same-scaffold-or-not criterion does not capture
  how far similarity must fall before performance degrades (motivation §2).
- **Novelty boundary.** This is the closest prior work. It compares the scaffold
  split against *one* alternative (UMAP clustering) in a virtual-screening
  setting. This study instead runs a *continuous difficulty sweep* along three
  independent axes (structural-distance, physicochemical-extrapolation, and
  chemical-space-extrapolation) and asks specifically how the TDC ADMET
  *leaderboard ranking* moves — including on a regression endpoint.

---

**[11] Kamuntavičius, Paquet, Bastas, Šalkauskas, Prat, Abdel Aty, Pabrinkis,
Norvaišas, Tal (Ro5). *Benchmarking ML in ADMET predictions: the practical
impact of feature representations in ligand-based models.*** Journal of
Cheminformatics 17, 108 (2025). DOI 10.1186/s13321-025-01041-0.

- Systematic comparison of 11 molecular representations × 5 model classes
  across 25 ADMET endpoints from TDC, NIH, and an industry (Biogen) data
  source, using repeated cross-validation with Friedman/Nemenyi hypothesis
  testing rather than single-hold-out comparison, plus a cross-laboratory
  transferability experiment.
- Supports: the general point that reported ADMET benchmarking conclusions
  are sensitive to evaluation-design choices, not only to which model is used
  (motivation §1) — a companion concern to this study's finding that the
  choice is also sensitive to *which split* is used.

---

**[12] Crucitti, Mosquera Orgueira. *Train–test splits matter more for
evaluation than for performance.*** Journal of Cheminformatics (2026),
published online 4 August 2026. DOI 10.1186/s13321-026-01266-7.

- Compares 15 splitting strategies (four method families, including
  Kennard–Stone/SPXY structure-aware splits and cluster-shuffle splits) across
  15 generic drug-discovery QSAR datasets. Reports that splitter choice moves
  the *reliability* of a performance estimate far more than it moves *realised*
  performance, and finds comparatively little effect on which model class is
  selected.
- **Novelty boundary.** This is the closest prior work to this study's core
  question, found only via post-hoc comparison against recent Journal of
  Cheminformatics literature (not during the original literature search) —
  see the note below. Its "little effect on model selection" finding appears,
  on its face, to sit in tension with this study's headline result (split axis
  changes which model tops a fixed TDC ADMET leaderboard on all eight
  endpoints tested). The papers likely do not actually conflict: this study
  asks about a single-winner criterion on one fixed leaderboard per endpoint,
  which is far more sensitive to small rank perturbations than an
  average-performance or model-class-level comparison across many datasets.
  Discussed in the paper's Results-and-discussion section, not dismissed.
- **Verification note.** Full text was inaccessible (Springer/BioMed Central
  cookie-auth wall; too recent for a PMC mirror). Bibliographic details
  (title, authors, DOI, date) are corroborated by Semantic Scholar and
  Crossref; the qualitative findings above are corroborated consistently
  across independent search-engine summaries of the abstract, but exact
  reported statistics (e.g. effect-size figures) were not independently
  verified against the primary text and are deliberately not quoted in the
  paper.

---

**Limitation ② has no supporting prior work cited here** — that predictive
reliability is uneven across the chemical space carved out by a single scaffold
assignment is stated as this study's own contribution. (An earlier draft cited
an indirect, weakly-related arXiv preprint on conformal-prediction calibration
for this point; it was dropped as its connection to split-boundary sensitivity
was too loose, and its unreviewed, non-institutional provenance did not
warrant the marginal support it added. The paper's practical-implications
discussion does now point to CPSign — Arvidsson McShane et al., *Journal of
Cheminformatics* 16, 75 (2024), DOI 10.1186/s13321-024-00870-9 — as an example
of existing open conformal-prediction tooling; that citation supports a
"tooling exists" aside, not this limitation, so it is not numbered here.)

---

## Model-choice justification (cited in [`related-work.md`](related-work.md))

**[6] Tian, Ketkar, Tao. *ADMETboost: a web server for accurate ADMET
prediction.*** J. Mol. Model. 28, 408 (2022). Based on the winning entry to the
2022 TDC ADMET prediction challenge.

- An XGBoost pipeline: 1st on 18 / 22 TDC ADMET tasks, top-3 on 21 / 22.
  **Verified** against the paper.
- Supports: gradient-boosted trees as the repeatedly validated TDC ADMET
  front-runner.

**[7] Notwell & Wood. *ADMET property prediction through combinations of
molecular fingerprints.*** arXiv:2310.00174, 29 September 2023.
<https://arxiv.org/abs/2310.00174>

- Random forest / SVM on ECFP beat the deep-learning methods of the time.
  Their best configuration adds a supervised-masking GIN fingerprint to
  CatBoost + ECFP/Avalon/ErG + 200 RDKit descriptors, reaching **top-1 on 11/22
  and top-3 on 19/22** TDC ADMET tasks (without the GIN fingerprint: top-1 6/22,
  top-3 16/22). **Verified** against the paper.
- Supports: tree ensembles / classical models over contemporary DL on TDC ADMET.

**[8] Hollmann, Müller, Purucker, Krishnakumar, Körfer, Hoo, Schirrmeister,
Hutter. *Accurate predictions on small data with a tabular foundation model.***
Nature 637, 319–326 (2025). DOI 10.1038/s41586-024-08328-6.

- TabPFN, a transformer pre-trained on synthetic tabular tasks, outperforms tuned
  gradient-boosted trees (XGBoost, CatBoost, LightGBM) on *general* tabular
  datasets up to ~10k rows / ~500 features, without dataset-specific tuning.
- **Condition:** general tabular data, not molecular; untuned.
- Supports: TabPFN as a serious comparator to boosted trees. *This study reproduces
  the "TabPFN ≈ CatBoost" picture only on the standard split; past it TabPFN's
  robustness is tree-like (see `results.md`).*

**[9] Pinto. *Superior Molecular Representations from Intermediate Encoder
Layers.*** arXiv:2506.06443, 6 June 2025 (v1).
<https://arxiv.org/abs/2506.06443>

- Appendix B, "Validating TabPFN Against a Strong Tree-Based Baseline": *"Due to
  compute constraints, we evaluated TabPFN and CatBoost on only 16 of the 22
  ADMET benchmarks... On these 16 tasks, TabPFN matched CatBoost's overall
  performance and even outperformed it on five tasks."* The CatBoost baseline is
  ECFP-1024 + Avalon-1024 + ErG-315 + 200 RDKit descriptors + a 300-d GIN
  embedding (2863 features), itself top-3 on 19/22 tasks. **Verified** against
  the paper text.
- **Condition:** TDC ADMET's standard leaderboard split (Bemis–Murcko
  scaffold).
- Supports: TabPFN benchmarked directly against boosted trees on TDC ADMET.
  *This study reproduces "TabPFN ≈ CatBoost" on `scaffold` (both anchor
  endpoints, within one seed SD).*

**[10] Ben Hicham, Rittig, Grohe, Mitsos. *Tabular foundation models for
in-context prediction of molecular properties.*** arXiv:2604.16123, 17 April
2026 (v1). <https://arxiv.org/abs/2604.16123>

- Table 1 / §2.1: TabPFN-CheMeleonFP (TabPFN + frozen CheMeleon embeddings)
  "achieves 50 wins out of 58 tasks, corresponding to an 86.2% win rate and an
  average rank of 4.52", vs. CatBoost-Mordred 19.0% and RF-Morgan 17.2%; 100%
  win rate on the 30 MoleculeACE tasks alone. The 58 tasks are 28 Polaris + 30
  MoleculeACE; Polaris draws some endpoints from TDC. **Verified** against the
  paper text.
- **Condition:** a *good* (learned) molecular representation, not raw
  fingerprints.
- Supports: TabPFN + representation over tree ensembles on molecular benchmarks.
  *This study's `tabpfn` uses PCA-compressed fingerprints (does not test [10]);
  `tabpfn_chemberta` uses the ChemBERTa embeddings and does. Result: partial
  reproduction — on the regression endpoint the ChemBERTa representation gives
  TabPFN the flattest degradation slope of any model (robustness parity with
  ChemBERTa + MLP), but on classification it does not help and neither variant
  tops a split (see `results.md`).*
