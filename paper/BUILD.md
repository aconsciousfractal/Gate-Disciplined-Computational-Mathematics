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
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
```

From a cold start (no `.aux` files) three post-BibTeX passes are required
before the `Label(s) may have changed` warning clears; with a warm `.aux`
two often suffice. Alternatively use `latexmk -pdf`.

Expected output (2026-08-03 maintenance build, MiKTeX-pdfTeX 4.23):

```text
Output written on gate_disciplined_computational_mathematics.pdf (24 pages, 398930 bytes).
```

Verified transcript state: 0 errors, 0 undefined citations or references,
0 overfull/underfull boxes, 0 BibTeX warnings, 55 bibliography entries.

Rebuilds are not byte-reproducible: the PDF embeds a creation timestamp
and document ID, so the byte size and hash of a fresh build will differ
from the checked-in PDF. The page count and a clean transcript are the
meaningful checks. `SHA256SUMS.txt` in this directory pins the exact
checked-in artifacts, not rebuild outputs.

Note: on some MiKTeX setups TeX tools return a nonzero shell code because
MiKTeX cannot write its own local log file; the LaTeX transcript
(`gate_disciplined_computational_mathematics.log`) is authoritative for
build health.
