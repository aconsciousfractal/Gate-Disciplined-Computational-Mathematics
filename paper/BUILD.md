# Build

Engine: pdfLaTeX with BibTeX. Standard LaTeX packages plus `lmodern`,
`natbib` (with the `plainnat` style), `tikz`, and `xurl`; `glyphtounicode`
is loaded for searchable PDF text.

Run from this directory:

```bash
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
bibtex gate_disciplined_computational_mathematics
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
```

The two post-BibTeX passes are required to resolve table and figure
cross-references.

Expected output (2026-07-09 draft):

```text
Output written on gate_disciplined_computational_mathematics.pdf (24 pages, 392921 bytes).
```

Verified transcript state: 0 errors, 0 undefined citations or references,
0 overfull/underfull boxes, 55 bibliography entries. One benign BibTeX
warning (empty year in `massot2020blueprint`; deliberate software
reference). Byte size may differ slightly across TeX distributions; the
page count and a clean transcript are the meaningful checks.

Note: on some MiKTeX setups TeX tools return a nonzero shell code because
MiKTeX cannot write its own local log file; the LaTeX transcript
(`gate_disciplined_computational_mathematics.log`) is authoritative for
build health.
