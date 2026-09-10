# References

Sources cited in [`motivation.md`](motivation.md). Details verified against the
listed URLs; page/section-level claims marked *(per full text)* are from the
paper body, not the abstract.

---

**[1] Benchling, *2026 Biotech AI Report*.**
Survey of ~100 biotech / pharma organisations actively using AI in R&D,
conducted November 2025 (North America 70%, Europe 30%; biopharma 59%, biotech
41%). Summarised by IntuitionLabs:
<https://intuitionlabs.ai/articles/ai-enablement-biotech-benchmark-report>

- Adoption by use case: literature review 76%, protein-structure prediction 71%,
  **generative molecular design 42%, biomarker analysis 40%, ADME prediction 29%**.
- Framing: *"Adoption fell sharply in areas requiring messier, harder-to-validate
  data … ADME prediction (29%)."*
- Supports: the ~29% ADME adoption figure and the argument that hard-to-validate
  tasks lag in uptake (motivation §1).

---

**[2] Huang, Fu, Gao, Zhao, Roohani, Leskovec, Coley, Xiao, Sun, Zitnik.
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

**[3] Guo, Hernández-Hernández, Ballester (Imperial College London).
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

**[4] Tursunbadalov & Tursunbadalov. *A Quiet Failure in Calibrated Virtual
Screening: Marginal Conformal Prediction Under-Covers the Minority Class, and a
Class-Conditional Fix Recovers It.*** arXiv:2607.06605, 7 July 2026.
<https://arxiv.org/abs/2607.06605>

- Marginal conformal prediction meets its global coverage target but
  under-covers the minority class (blood-brain-barrier minority coverage 64.8%,
  clinical-trial toxicity 4.2%); the effect persists across random forest, a
  graph network and a frozen chemical language model, and **generic molecular
  scaffolds are identified as failure hotspots**.
- Supports (**indirectly / weak**): limitation ② — that predictive reliability is
  not uniform across the chemical space carved out by a single scaffold
  assignment. The connection is loose: the paper's subject is conformal-prediction
  calibration, not split-boundary sensitivity. *Re-check the specific
  split-to-split variability claim against the full text before citing it for
  that point.*
- Limitation ② otherwise has no direct prior work and is stated as this study's
  own contribution.

---

## Model-choice justification (cited in [`related-work.md`](related-work.md))

**[5] Tian, Ketkar, Tao. *ADMETboost: a web server for accurate ADMET
prediction.*** J. Mol. Model. 28, 408 (2022). Based on the winning entry to the
2022 TDC ADMET prediction challenge.

- An XGBoost pipeline: 1st on 18 / 22 TDC ADMET tasks, top-3 on 21 / 22 *(per
  user; verify task counts against the paper)*.
- Supports: gradient-boosted trees as the repeatedly validated TDC ADMET
  front-runner.

**[6] Notwell & Wood. *ADMET property prediction through combinations of
molecular fingerprints.*** arXiv:2310.00174, 2023.

- Random forest / SVM on ECFP beat the deep-learning methods of the time;
  CatBoost + multiple fingerprints reached top-3 on 19 / 22 tasks *(per user;
  verify against the paper)*.
- Supports: tree ensembles / classical models over contemporary DL on TDC ADMET.

**[7] Hollmann, Müller, Purucker, Krishnakumar, Körfer, Hoo, Schirrmeister,
Hutter. *Accurate predictions on small data with a tabular foundation model.***
Nature 637, 319–326 (2025). DOI 10.1038/s41586-024-08328-6.

- TabPFN, a transformer pre-trained on synthetic tabular tasks, outperforms tuned
  gradient-boosted trees (XGBoost, CatBoost, LightGBM) on *general* tabular
  datasets up to ~10k rows / ~500 features, without dataset-specific tuning.
- **Condition:** general tabular data, not molecular; untuned.
- Supports: TabPFN as a serious comparator to boosted trees. *This study reproduces
  the "TabPFN ≈ CatBoost" picture only on the standard split; past it TabPFN's
  robustness is tree-like (see `results.md`).*

**[8] Pinto (2025).** *(citation details per user — to be completed.)*

- On 16 of 22 TDC ADMET tasks: TabPFN on par with CatBoost, ahead on 5.
- **Condition:** TDC ADMET, the **standard scaffold split**.
- Supports: TabPFN benchmarked directly against boosted trees on TDC ADMET.
  *This study reproduces "TabPFN ≈ CatBoost" on `scaffold` (both anchor
  endpoints, within one seed SD).*

**[9] Ben Hicham et al. (2026).** *(citation details per user — to be
completed.)*

- On Polaris and MoleculeACE (some TDC tasks included): TabPFN **paired with a
  good molecular representation** beat CatBoost / XGBoost / RF, win rate
  86.2% vs 19.0%.
- **Condition:** a *good* (learned) molecular representation, not raw
  fingerprints.
- Supports: TabPFN + representation over tree ensembles on molecular benchmarks.
  *This study's `tabpfn` uses PCA-compressed fingerprints (does not test [9]);
  `tabpfn_chemberta` uses the ChemBERTa embeddings and does. Result: partial
  reproduction — on the regression endpoint the ChemBERTa representation gives
  TabPFN the flattest degradation slope of any model (robustness parity with
  ChemBERTa + MLP), but on classification it does not help and neither variant
  tops a split (see `results.md`).*

> [8] and [9] could not be independently verified here; fill in the full
> bibliographic details and re-check the figures before submission.
