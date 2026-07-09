# Publication Red-Team Report

Date: 2026-07-09
Scope: this repository as a public-draft candidate (paper draft in
`paper/` plus the PAPP methodology export), before any remote publication.
Verdict: **public-draft candidate; HOLD for remote publication, release
tag, and DOI pending maintainer approval.**

## Method

Independent review passes over the full repository, following the
red-team categories of the PAPP standard (`docs/RED_TEAM_STANDARD.md`),
plus an external reviewer pass. Checks were re-run after every fix.

## Checks Performed

| Check | Result |
| --- | --- |
| Claim boundary: no autonomous-prover, no external-validation, no publication claims | pass |
| Paper builds from source (cold start; see `paper/BUILD.md`) | pass — 24 pages, clean transcript, 0 BibTeX warnings |
| Bibliography: all entries cited, no orphans (55/55) | pass |
| Case-study snapshot auditable | pass — full hashes in `CASE_STUDY_SNAPSHOT_LOCK.md`; pins verified as ancestors of the public heads |
| Case-study and vignette URLs live | pass (2026-07-09) |
| Smoke validator | pass (`papp-methodology validation: pass`) |
| Toy replay | pass (expected parity output) |
| Leak scan: no private paths or internal-workspace references (text files, LaTeX source, raw PDF bytes, PDF metadata) | pass |
| Artifact integrity | pass — `paper/SHA256SUMS.txt` self-verifies; `paper_package_manifest.json` instantiates the repository's own schema |
| No build byproducts or caches tracked | pass |

## Findings Fixed Before This Report

1. Build docs understated the passes needed: a cold build requires three
   post-BibTeX `pdflatex` passes (verified empirically). `BUILD.md` and
   `REPRODUCE.md` now say so and offer `latexmk` as an alternative.
2. The validator was described as schema validation; it is a smoke
   validator (required files/keys, selected enums, language patterns).
   Wording corrected in `README.md`, `REPRODUCE.md`, the export manifest,
   and the script docstring.
3. One bibliography entry (leanblueprint) lacked a year, producing the
   only BibTeX warning; year verified against the public repository
   (created 2021) and fixed. Zero BibTeX warnings remain.
4. The paper's evidence snapshot was pinned by short hashes only; full
   hashes, replay claims, and tag status are now locked in
   `CASE_STUDY_SNAPSHOT_LOCK.md`, and the paper's availability section
   points to it.
5. Rebuild non-byte-reproducibility (embedded timestamp/document ID) is
   now stated explicitly next to the SHA256 sums.

## Accepted Deviations (deliberate, documented)

- RO-Crate is cited at specification 1.2 (explicitly versioned and dated
  in the bibliography entry) although a newer specification exists; the
  citation is contextual, not a version recommendation.
- The validator prints `papp-methodology validation: ...` — the name of
  the methodology component, retained after the repository was renamed to
  the paper title.
- The validator's scrub patterns necessarily name the tokens they block;
  this is inherent to a self-scanning public repository.

## Pending Before Publication (maintainer gates)

- Create the remote repository and push (none configured yet).
- Release tag for this repository; update `CITATION.cff`
  `date-released` to the actual release date.
- Archival DOI decision for the paper and, optionally, the repository.
- Release tags / DOIs for the case-study repositories (tracked in
  `CASE_STUDY_SNAPSHOT_LOCK.md`).

## Post-Report Update (same day, 2026-07-09)

The maintainer published the repository at
`https://github.com/aconsciousfractal/Gate-Disciplined-Computational-Mathematics`
and release tag `v0.1.0-public-draft` was created; `CITATION.cff`
`date-released` (2026-07-09) matches the actual release date, and the
paper's availability section was updated to reflect publication. Still
pending: archival DOI decision, and release tags/DOIs for the case-study
repositories.
