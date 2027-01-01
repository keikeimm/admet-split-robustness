# Journal of Cheminformatics — submission regulations (condensed)

> Compiled from the journal's author guidelines and the BMC/SpringerOpen shared
> policies. Springer gated the live pages during retrieval, so **verify the
> specifics against the current guidelines before submission**:
> <https://link.springer.com/journal/13321/submission-guidelines> and the BMC
> "preparing your manuscript" pages.

## The journal

- Publisher: Springer Nature (BMC / SpringerOpen). **Fully open access**, articles
  published under **CC BY 4.0**. An article-processing charge (APC) applies;
  waivers/discounts exist for some countries and members.
- ISSN 1758-2946. Journal home `jcheminf.biomedcentral.com` →
  `link.springer.com/journal/13321`.
- **Submission system: Snapp** (Springer Nature Article Processing Platform;
  replaced Editorial Manager).
- Benchmark / evaluation studies are **explicitly within scope**.
- Peer review: single-blind by default; a transparent-peer-review option
  publishes the reports alongside the paper.
- Preprints (ChemRxiv, bioRxiv, arXiv) are **allowed and encouraged**; not
  treated as prior publication. Cite your own preprint.
- ORCID for the corresponding author is expected (added in Snapp).
- Screened with iThenticate; ICMJE authorship; CRediT contributor roles.

## Article types

Research article · Database article · Methodology article · Software article ·
Review · Short communication / Commentary · Editorial · Letter to the Editor ·
Correction.

→ **This study is a Research article** (`\dochead{Research}` in the template).

## Manuscript structure (research article)

1. **Title page** — title; full author names; affiliations; corresponding
   author + email; ORCIDs.
2. **Abstract** — structured: **Background**, **Results**, **Conclusion(s)**.
   ~350 words max. No citations, no undefined abbreviations.
3. **Keywords** — 3–10.
4. **Background** — context, prior work, the gap, the aim (no separate
   "Introduction" heading; BMC calls it Background).
5. **Methods** — enough detail to reproduce. (Software articles use
   **Implementation** instead.)
6. **Results and discussion** — may be one combined section or two.
7. **Conclusions** — stand-alone, no new results.
8. **List of abbreviations** (if any).
9. **Declarations** — mandatory subheadings, in this order:
   - Ethics approval and consent to participate (write "Not applicable")
   - Consent for publication ("Not applicable")
   - **Availability of data and materials** (see below — the important one)
   - Competing interests
   - Funding
   - Authors' contributions (CRediT)
   - Acknowledgements
   - Authors' information (optional)
10. **References**.

### Length

- **No page limit and no word limit** for research articles — the journal is
  online-only open access with no print-page constraint, and the APC is flat
  (not charged per page).
- The **only hard limit is the abstract**: ~350 words.
- No cap on references, figures, or tables (but each should be justified).
- Typical research articles run ~5,000--8,000 words of body text; this is a norm,
  not a rule. Concision is expected.

## Availability of data and materials — code & data policy

Journal of Cheminformatics enforces this strictly. The statement must give:

- **Where the code lives**: a public repository (GitHub/GitLab) with the URL.
- **A permanent archive**: a snapshot deposited at **Zenodo / figshare** (or
  similar) with a **DOI**, and a **tagged release / version** matching the paper.
- **An OSI-approved open-source licence** (this repo: MIT).
- **Operating environment**: language and version, key dependencies, OS.
- **Data provenance**: datasets used, how to obtain them (here: TDC, retrieved
  via `PyTDC`), and any processing (here: canonical-SMILES deduplication).
- Any restrictions (none here).

Draft statement for this study:

> The source code, configuration, and analysis scripts are available at
> `https://github.com/keikeimm/admet-split-robustness` under the MIT licence, and
> archived at Zenodo (`DOI: 10.5281/zenodo.25785783`, tag `v1.0.0`). All
> datasets are from the Therapeutics Data Commons ADMET benchmark and are
> downloaded automatically by the pipeline via `PyTDC`. The environment
> (Python 3.11, CPU-only) is pinned in `pyproject.toml` / `uv.lock`; `make
> reproduce` regenerates every table and figure from the raw data.

## References

- **BMC numbered (Vancouver) style.** Cite in square brackets `[1]`, numbered in
  order of first appearance.
- BibTeX style file: **`bmc-mathphys.bst`** (included in `paper/`).
- Abbreviate journal names; include **DOIs**; include URLs + access dates for web
  resources / preprints.

## Figures

- Submit **as separate files**, not embedded in the `.tex` (the template blanks
  `\includegraphics` on purpose). Figure **legends go in the manuscript text**.
- Formats: EPS, PDF, PNG, TIFF, or JPEG.
- Resolution: ≥ **300 dpi** for photographic content, ≥ **600 dpi** for line art /
  charts (1200 dpi ideal for pure line art).
- Sizing: ≤ ~85 mm wide (single column) or ≤ ~170 mm (double column). Sans-serif
  labels (Arial/Helvetica), ≥ 8 pt at final size.
- Number in citation order; refer to every figure in the text.
- This study's figures: the five vector PDFs in `../results/figures/`
  (`axis_diagram`, `ranking_stability_1`, `ranking_stability_2`, `degradation`,
  `axis_comparison`), written by `src/analysis.py`. Submit these, not the PNGs
  of the same name (README previews). Each prints within 170 mm x 225 mm with
  no label under 8 pt; `src/analysis.py` warns if a change breaks that. The rank
  heatmap is deliberately two files: eight panels of printed rank digits cannot
  be set inside the height limit (see the caption and PR #6).

## Tables

- Editable text / LaTeX tables (not images). Numbered, cited in order, each with a
  title/legend.

## Additional (supplementary) files

- Allowed; standard formats; each described under an **Additional Files** section
  with format and viewing notes. Candidates here: the full per-cell metrics
  (`results/analysis/*.csv`), the split-difficulty tables.
