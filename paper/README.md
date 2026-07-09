# The Paper

```text
Gate-Disciplined Computational Mathematics:
A Provenance-First Protocol for Claim-Safe Research Artifacts
```

Author: Oleksiy Babanskyy.

Status: public draft (preprint candidate). Not yet published in a journal or
preprint archive, and no DOI has been minted; this repository is public at
`https://github.com/aconsciousfractal/Gate-Disciplined-Computational-Mathematics`
with release tag `v0.1.0-public-draft`. The draft is included here so the
paper and its methodology export travel together.

## Contents

- `gate_disciplined_computational_mathematics.tex` - canonical LaTeX source.
- `refs.bib` - bibliography (55 entries).
- `gate_disciplined_computational_mathematics.pdf` - built PDF (24 pages).
- `BUILD.md` - build commands and expected output.
- `paper_package_manifest.json` - artifact manifest (instance of
  `schemas/paper_package_manifest.schema.json`).
- `SHA256SUMS.txt` - hashes of the checked-in paper artifacts
  (verify with `sha256sum -c SHA256SUMS.txt` from this directory).

The evidence snapshot behind the paper's case studies is pinned with full
commit hashes in `../docs/CASE_STUDY_SNAPSHOT_LOCK.md`.

## Relationship To This Repository

The paper introduces PAPP v4, the protocol whose public methodology export
is this repository (docs, templates, schemas, agent protocols, examples).
The paper is the reference description; the repository is the reusable
tooling. To cite the paper, use the `preferred-citation` entry in the
repository's `CITATION.cff`.

## Claim Boundary

The paper presents a claim-governance protocol, exercised through two
first-pass case-study retrofits and supporting vignettes. It does not claim
autonomous theorem proving, external replication, or independent adoption;
the paper's own non-claims table (Limitations section) is the authoritative
boundary.
