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

**[3] Tomin, Bodaghi-Namileh, Schwartz, Samudrala, Falls. *Gaps in AI-Driven
Pharmacokinetic Property Prediction for Early Drug Development: A Scoping
Review.*** J. Chem. Inf. Model. 66(16), 9761–9783 (2026).
DOI 10.1021/acs.jcim.6c01331.

- *(per full text)* Identifies barriers to AI-driven PK prediction beyond raw
  accuracy: restricted access to *in vivo*/clinical PK data (largely retained
  by industry, not released after successful or failed trials); the high
  cost and consequent scarcity of some measurements (e.g. brain PK); and
  heterogeneity across studies in datasets, endpoints, curation, and
  validation strategies that makes reported model performance difficult to
  compare directly.
- Supports: that the industry-adoption trust gap (see [2]) is not only about
  model accuracy — data scarcity/access and cross-study benchmarking
  heterogeneity are separate, documented barriers (motivation §1). The last
  point (benchmarking heterogeneity) is a different failure mode from the one
  this study addresses (single-split sensitivity *within* one benchmark, TDC
  ADMET) but is the same broader concern: reported performance is hard to
  trust or compare without a clearly specified, representative evaluation
  protocol.

---

**[4] Huang, Fu, Gao, Zhao, Roohani, Leskovec, Coley, Xiao, Sun, Zitnik.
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

**[5] Sheridan, Feuston, Maiorov, Kearsley. *Similarity to Molecules in the
Training Set Is a Good Discriminator for Prediction Accuracy in QSAR.***
J. Chem. Inf. Comput. Sci. 44(6), 1912–1928 (2004). DOI 10.1021/ci049782w.

- Asks directly how well a QSAR model predicts the activity of a molecule
  *not* in the training set; across 20 in-house activity datasets, similarity
  of the query molecule to its nearest neighbour(s) in the training set (and
  neighbour count) is a good discriminator of prediction accuracy for
  compounds outside that set.
- Supports: that the concern motivating TDC's scaffold split — generalising to
  structurally distant, previously unseen compounds — is not new to
  benchmark-era ML; it is a direct, empirically demonstrated QSAR finding from
  2004, roughly 17 years before TDC (motivation §1). Also the direct precedent
  for this study's own difficulty metric (nearest-neighbour Tanimoto
  similarity to the training set).

**[6] Netzeva, Worth, Aldenberg, Benigni, Cronin, Gramatica, Jaworska, Kahn,
Klopman, Marchant, Myatt, Nikolova-Jeliazkova, Patlewicz, Perkins, Roberts,
Schultz, Stanton, van de Sandt, Tong, Veith, Yang. *Current Status of Methods
for Defining the Applicability Domain of (Quantitative) Structure-Activity
Relationships. The Report and Recommendations of ECVAM Workshop 52.*** Altern.
Lab. Anim. (ATLA) 33(2), 155–173 (2005). DOI 10.1177/026119290503300209.

- Report of an ECVAM expert workshop (Ispra, Sept.\ 2004) reviewing and
  formalising methods for defining the **applicability domain** of (Q)SARs —
  the chemical-space region within which a model's predictions can be trusted,
  as opposed to extrapolation onto genuinely novel chemistry.
- Supports: that "can this model be trusted on chemistry outside what it was
  trained on" is a foundational, decades-old QSAR question (applicability
  domain), not a concern introduced by modern ML benchmarks — this study's
  split-difficulty sweep is, in effect, a systematic probe of applicability-
  domain boundaries (motivation §1).

---

**[7] Guo, Hernández-Hernández, Ballester (Imperial College London).
*Scaffold Splits Overestimate Virtual Screening Performance.*** arXiv:2406.00873,
2 June 2024. <https://arxiv.org/abs/2406.00873>

- Scaffold splits inflate virtual-screening performance estimates because
  molecules with *different* scaffolds are often structurally similar, so
  train / test similarity stays unrealistically high. Proposes UMAP-based
  clustering as a more realistic, continuous alternative.
- Supports: limitation ① — a same-scaffold-or-not criterion does not capture
  how far similarity must fall before performance degrades (motivation §2).
- **Novelty boundary.** This is the closest prior work. It compares the scaffold
  split against *one* alternative (UMAP clustering) in a virtual-screening
  setting. This study instead runs a *continuous difficulty sweep* along two
  independent axes (structural-cluster and physicochemical-extrapolation) and
  asks specifically how the TDC ADMET *leaderboard ranking* moves — including on
  a regression endpoint.

---

**Limitation ② has no supporting prior work cited here** — that predictive
reliability is uneven across the chemical space carved out by a single scaffold
assignment is stated as this study's own contribution. (An earlier draft cited
an indirect, weakly-related arXiv preprint on conformal-prediction calibration
for this point; it was dropped as its connection to split-boundary sensitivity
was too loose, and its unreviewed, non-institutional provenance did not
warrant the marginal support it added.)

---

## Model-choice justification (cited in [`related-work.md`](related-work.md))

**[8] Tian, Ketkar, Tao. *ADMETboost: a web server for accurate ADMET
prediction.*** J. Mol. Model. 28, 408 (2022). Based on the winning entry to the
2022 TDC ADMET prediction challenge.

- An XGBoost pipeline: 1st on 18 / 22 TDC ADMET tasks, top-3 on 21 / 22.
  **Verified** against the paper.
- Supports: gradient-boosted trees as the repeatedly validated TDC ADMET
  front-runner.

**[9] Notwell & Wood. *ADMET property prediction through combinations of
molecular fingerprints.*** arXiv:2310.00174, 29 September 2023.
<https://arxiv.org/abs/2310.00174>

- Random forest / SVM on ECFP beat the deep-learning methods of the time.
  Their best configuration adds a supervised-masking GIN fingerprint to
  CatBoost + ECFP/Avalon/ErG + 200 RDKit descriptors, reaching **top-1 on 11/22
  and top-3 on 19/22** TDC ADMET tasks (without the GIN fingerprint: top-1 6/22,
  top-3 16/22). **Verified** against the paper.
- Supports: tree ensembles / classical models over contemporary DL on TDC ADMET.

**[10] Hollmann, Müller, Purucker, Krishnakumar, Körfer, Hoo, Schirrmeister,
Hutter. *Accurate predictions on small data with a tabular foundation model.***
Nature 637, 319–326 (2025). DOI 10.1038/s41586-024-08328-6.

- TabPFN, a transformer pre-trained on synthetic tabular tasks, outperforms tuned
  gradient-boosted trees (XGBoost, CatBoost, LightGBM) on *general* tabular
  datasets up to ~10k rows / ~500 features, without dataset-specific tuning.
- **Condition:** general tabular data, not molecular; untuned.
- Supports: TabPFN as a serious comparator to boosted trees. *This study reproduces
  the "TabPFN ≈ CatBoost" picture only on the standard split; past it TabPFN's
  robustness is tree-like (see `results.md`).*

**[11] Pinto. *Superior Molecular Representations from Intermediate Encoder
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

**[12] Ben Hicham, Rittig, Grohe, Mitsos. *Tabular foundation models for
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
  *This study's `tabpfn` uses PCA-compressed fingerprints (does not test [12]);
  `tabpfn_chemberta` uses the ChemBERTa embeddings and does. Result: partial
  reproduction — on the regression endpoint the ChemBERTa representation gives
  TabPFN the flattest degradation slope of any model (robustness parity with
  ChemBERTa + MLP), but on classification it does not help and neither variant
  tops a split (see `results.md`).*
