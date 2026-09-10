# paper/

Manuscript workspace for the *Journal of Cheminformatics* submission.

| file | what it is |
| --- | --- |
| [`journal-of-cheminformatics-guide.md`](journal-of-cheminformatics-guide.md) | condensed submission regulations (structure, data/code availability, figures, references, no page limit) |
| `main-ja.tex` | **working draft, Japanese.** Full text with the actual numbers from `../results/analysis/`. Compile with LuaLaTeX (`bxjsarticle` + luatexja). For review / iteration. |
| `main.tex` | **submission skeleton, English.** BMC `bmcart` class, section scaffold with `[TODO]` markers. This is the file that goes to the journal once the draft is settled and translated. |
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
`texlive-lang-japanese`). `main-ja.pdf` is 13 pages, `main.pdf` 9 (grows as the
8-endpoint results and discussion are added; re-check page counts after each
`make paper`).
`main.tex` follows `template/bmc_article.tex`; `main-ja.tex` uses `bxjsarticle`,
so a standard TeX Live renders the Japanese with no extra fonts.

## Provenance of the LaTeX template

`bmcart.cls`, `bmc-mathphys.bst`, and `template/bmc_article.tex` are BioMed
Central's official LaTeX template, distributed under the LaTeX Project Public
License. Canonical source:
<http://media.biomedcentral.com/content/production/bmc_article-tex.zip>
(linked from the BMC LaTeX support page). The copies here came from a public
mirror; **re-download the official zip before final submission** in case the
class has been updated, and check the live guidelines page.
