# paper/

Manuscript workspace for the *Journal of Cheminformatics* submission.

| file | what it is |
| --- | --- |
| [`journal-of-cheminformatics-guide.md`](journal-of-cheminformatics-guide.md) | condensed submission regulations (structure, data/code availability, figures, references, submission system) |
| `main.tex` | the manuscript, in BMC `bmcart` format, pre-filled with this study's structure and `[TODO]` markers |
| `references.bib` | bibliography (BMC `bmc-mathphys` style); entries mirror [`../docs/references.md`](../docs/references.md) |
| `bmcart.cls`, `bmc-mathphys.bst` | the BMC LaTeX class + BibTeX style, copied here so `main.tex` compiles as-is |
| `template/` | the **pristine** BMC template bundle (`bmc_article.tex` example + class + style + example `.bib`) — untouched reference |

## Build

```bash
cd paper
pdflatex main
bibtex   main
pdflatex main
pdflatex main
```

(Not compile-tested in this repo — no TeX distribution on the dev machine. The
class and style files are BMC's official ones and `main.tex` follows
`template/bmc_article.tex`.)

## Provenance of the LaTeX template

`bmcart.cls` (v… see header), `bmc-mathphys.bst`, and `template/bmc_article.tex`
are BioMed Central's official LaTeX template, distributed under the LaTeX Project
Public License. Canonical source:
<http://media.biomedcentral.com/content/production/bmc_article-tex.zip>
(linked from the BMC LaTeX support page). The copies here were retrieved from a
public mirror; **re-download the official zip before final submission** in case
the class has been updated, and check the live guidelines page (see the guide).
