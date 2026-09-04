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
