# paper/

Manuscript workspace for the *Journal of Cheminformatics* submission.

| file | what it is |
| --- | --- |
| [`journal-of-cheminformatics-guide.md`](journal-of-cheminformatics-guide.md) | condensed submission regulations (structure, data/code availability, figures, references, no page limit) |
| `main-ja.tex` | **Japanese counterpart of `main.tex`.** Full text with the actual numbers from `../results/analysis/`. Compile with LuaLaTeX (`bxjsarticle` + luatexja). For review / iteration; not submitted. |
| `main.tex` | **submission manuscript, English.** BMC `bmcart` class, full text from Abstract to Declarations. The Zenodo DOI in "Availability of data and materials" is reserved and resolves once the record is published. This is the file that goes to the journal. |
| `references.bib` | bibliography; entries mirror [`../docs/references.md`](../docs/references.md) (all verified against the cited sources) |
| `bmcart.cls`, `bmc-mathphys.bst` | BMC's official LaTeX class + BibTeX style (LPPL), so `main.tex` compiles as-is |
| `template/` | the **pristine** BMC template bundle — untouched reference |

Tracked in git: `.tex`, `.bib`, `.pdf`. All other compile artefacts (`.aux`,
`.bbl`, `.log`, …) are git-ignored. Figures live in `../results/figures/`.

## Build

`make paper` (from the repo root) builds both PDFs. Or manually, from `paper/`:

```bash
# Japanese draft (LuaLaTeX + luatexja)
lualatex main-ja && bibtex main-ja && lualatex main-ja && lualatex main-ja

# English submission version (pdfLaTeX + BMC bmcart)
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

Both compile cleanly (TeX Live 2024/2025: `texlive-latex-recommended`,
`texlive-latex-extra`, `texlive-fonts-recommended`, `texlive-luatex`,
`texlive-lang-japanese`). As committed, `main-ja.pdf` is 24 pages and
`main.pdf` 20, figures included (the journal sets no page limit).
`main.tex` follows `template/bmc_article.tex`; `main-ja.tex` uses `bxjsarticle`,
so a standard TeX Live renders the Japanese with no extra fonts.

## Provenance of the LaTeX template

`bmcart.cls`, `bmc-mathphys.bst`, and `template/bmc_article.tex` are BioMed
Central's official LaTeX template, distributed under the LaTeX Project Public
License. Canonical source:
<http://media.biomedcentral.com/content/production/bmc_article-tex.zip>.
The copies here came from a public mirror: the template is v1.06 (8 June 2012)
and `bmcart.cls` is dated 2017/07/31.

**Checked 2026-12-30:** Springer Nature's current guidance recommends its own
LaTeX authoring template (`sn-jnl.cls`, v3.1, December 2024 on Overleaf) for
all its journals, BMC included, rather than `bmcart`. `main.tex` has not been
moved to it yet. No page seen in that check says `bmcart` submissions are
refused, but do not assume the old zip above is still current. Sources:
[LaTeX author support](https://www.springernature.com/gp/authors/campaigns/latex-author-support),
[template on Overleaf](https://www.overleaf.com/latex/templates/springer-nature-latex-template/myxmhdsbzkyd).
