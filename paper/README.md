# The PAPP Method Reference

```text
PAPP Method Reference:
Gate-Disciplined Computational Mathematics for Claim-Disciplined Research
```

Author: Oleksiy Babanskyy.

Status: `v0.2.0`, `versioned_reference`. Review outcome,
owner authority, commit, push, tag, archive, publication, and release state are
external to these bytes and must be determined from an exact Git ref and
detached event records. The predecessor public baseline is
`v0.1.1-public-draft` (2026-08-03).

## Contents

- `gate_disciplined_computational_mathematics.tex` — canonical LaTeX source.
- `refs.bib` — bibliography database (62 entries; 43 cited references).
- `gate_disciplined_computational_mathematics.pdf` — built candidate PDF
  (23 pages).
- `BUILD.md` — build commands and verified transcript state.
- `paper_package_manifest.json` — machine-readable candidate package manifest
  conforming to `../schemas/paper_package_manifest.schema.json`; it enumerates
  the exhaustive repository payload, not merely the paper directory.
- `SHA256SUMS.txt` — root-relative hashes of payload plus manifest, excluding
  the checksum file's own bytes. Use the repository validator, or run
  `sha256sum -c paper/SHA256SUMS.txt` from the repository root.

The manifest is a content-addressed candidate snapshot. Any review receipt must
remain detached outside this repository and cover the exact payload, manifest,
and checksum set. It records review coverage only and does not mutate reviewed
candidate bytes or grant release authority.

The two public examples are documented in `../docs/CASE_STUDIES.md`. Their
evidence pins, availability observations, and non-promotion boundary are kept
in `../docs/CASE_STUDY_SNAPSHOT_LOCK.md`.

## Relationship to this repository

The manuscript is the canonical, professional explanation of the method. The
repository provides the corresponding public profiles, schemas, templates,
examples, self-application records, validator, tests, and reviewer guidance.
The reader-facing name is **PAPP Method Reference**.

The method reference describes a typed research spine, scoped claim levels, explicit
unknowns and ceilings, provenance and replay contracts, certificate and
theorem-import boundaries, negative routes, review receipts, human authority,
agent-exposure disclosure, software-capability identity, and release evidence.
Profiles are conditional: projects materialize only the contracts made
load-bearing by their claims.

## Claim boundary

The manuscript describes a research-governance method and the lessons used to
evolve it. It does not claim demonstrated usability, superiority, error or
maintenance reduction, external replication, independent adoption, autonomous
theorem proving, or release readiness. Digests bind identity; they do not prove
truth, validity, independence, execution, or review quality. The manuscript's
non-claims and limitations sections are authoritative.

The payload itself does not declare what external review or distribution event
has occurred. Those states are evaluated against the exact Git identity and
detached records without editing the reviewed subject.
