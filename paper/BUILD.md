# Build

Engine: pdfLaTeX with BibTeX. Standard LaTeX packages plus `lmodern`,
`natbib` (with the `plainnat` style), `tikz`, and `xurl`; `glyphtounicode`
is loaded for searchable PDF text.

## Author Build

Run from this directory only while authoring a new candidate:

```bash
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
bibtex gate_disciplined_computational_mathematics
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
```

From a cold start (no `.aux` files), three post-BibTeX passes are required
before cross-references stabilize. With a warm `.aux`, two often suffice.
Alternatively use `latexmk -pdf`.

Expected checked-in candidate output (MiKTeX-pdfTeX 1.40.28; BibTeX 0.99e):

```text
Output written on gate_disciplined_computational_mathematics.pdf (23 pages, 435423 bytes).
```

Verified LaTeX/BibTeX transcript state (`.log` and `.blg`): 0 errors, 0
warnings, 0 undefined citations or references, and 0 overfull/underfull boxes.
Distribution-administration messages emitted outside those transcripts are
reported separately and are not counted as manuscript warnings; every build
invocation must nevertheless exit with code 0. `refs.bib` contains 62 database
entries; the candidate manuscript cites 43 references. This build emitted the
external MiKTeX administration message `So far, you have not checked for MiKTeX
updates.`; all five build invocations nevertheless exited with code 0.

Byte identity is not promised across distinct TeX distributions or engine
revisions. The page count and a clean transcript are the portable rebuild
checks; the checked-in checksum binds the exact distributed PDF. After the
final build and all substantive edits, run
`python -B scripts/refresh_candidate_identity.py --write` from the repository root.
`SHA256SUMS.txt` then pins the exhaustive candidate payload plus manifest while
excluding its own bytes; it does not claim that arbitrary future rebuilds are
byte-identical.

The package is version `v0.2.0` with status `versioned_reference`. These build
checks do not grant
review, release, adoption, or claim-promotion authority.

## Reviewer Build

A formal reviewer MUST NOT run the author build over frozen candidate bytes.
Copy the repository to a disposable directory outside the candidate, omit
`.git` and generated auxiliaries, build the copied `paper/` directory with the
same five invocations, and inspect the copied log/PDF. Require the declared
page count and clean transcript, then discard the copy. Do not copy its PDF or
auxiliaries back. Before and after review, run from the frozen candidate:

```bash
python -B scripts/refresh_candidate_identity.py --check
```

Both checks must report the same manifest, checksum, and canonical
review-subject digests.
