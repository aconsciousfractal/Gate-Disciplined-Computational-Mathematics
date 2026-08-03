# Reproduce

This repository is methodology-first. Its reproducibility surface is therefore
structure and template validation, not a heavy computational replay.

Recommended checks (smoke validation: required files, required JSON keys,
selected enums, and public-language patterns — not full JSON Schema
validation):

```bash
python scripts/validate_methodology.py
```

Expected result:

```text
paper-package integrity: pass (6 files)
papp-methodology validation: pass (18 JSON files, 9 templates, 9 example files)
```

Paper-specific repositories should add their own `REPRODUCE.md` with exact
commands, expected outputs, runtime notes, and artifact write policy.

Optional toy replay:

```bash
python examples/finite_replay_toy/scripts/replay.py
```

Expected output:

```text
0:even
1:odd
2:even
3:odd
```

The validator above checks the manifest and every entry in the paper checksum
file. The same paper-artifact integrity check can also be run directly:

```bash
cd paper
sha256sum -c SHA256SUMS.txt
```

Optional paper build (requires a LaTeX distribution; commands, expected
output, and caveats in `paper/BUILD.md` — three post-BibTeX passes are
needed from a cold start, or use `latexmk -pdf`):

```bash
cd paper
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
bibtex gate_disciplined_computational_mathematics
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
pdflatex -interaction=nonstopmode gate_disciplined_computational_mathematics.tex
```

Expected result: `gate_disciplined_computational_mathematics.pdf`, 24 pages,
clean transcript. Rebuilds are not byte-reproducible (embedded timestamp and
document ID), so a fresh build will not match `SHA256SUMS.txt`; the sums pin
the checked-in artifacts.
