# PAPP Method Reference

This repository contains the PAPP Method Reference: a gate-disciplined method
for connecting research questions, sources, computational production,
artifacts, statements, scoped claims, review, human authority, and public
release evidence.

The current method reference is `v0.2.0`, with intrinsic document status
`versioned_reference`. Review outcome, owner authority, commit, push, tag, archive,
publication, and other distribution events are deliberately not embedded in
the payload; consult an exact Git ref and detached event records. Its
predecessor public baseline is
`v0.1.1-public-draft` (2026-08-03, commit
`8c591454ef62d06fd024c196e002b60f068b2b09`).

## What The Method Does

The core defines a typed logical spine:

```text
source -> work -> production -> artifact -> statement -> applicability -> claim
```

Every governed claim materializes `statement -> applicability -> claim`. Source,
work, production, and artifact nodes are materialized when they are
load-bearing. Missing triggers are declared `not_applicable` at the profile
boundary; empty evidence records are not manufactured.

The method keeps separate:

- statement, scope, bounds, assumptions, exclusions, and version;
- denominator and knowledge status;
- claim level, claim ceiling, and support ceiling;
- subject identity, review outcome, and reviewer authority;
- agent execution authority, claim-promotion authority, and release authority;
- software identity, execution evidence, and release readiness.

## Profiles

`core` applies to every record that opts into `v0.2.0`. Conditional
profiles activate only when their trigger is present:

1. `core`
2. `source_provenance`
3. `replay`
4. `certificate`
5. `theorem_import`
6. `formal_proof`
7. `negative_route`
8. `agent_exposure`
9. `software_capability`
10. `public_release`

The machine-readable catalog and public inventory are in
`method_profile.json`.

This repository is also the method's own governed candidate. Its core,
source-provenance, agent-exposure, software-capability, and public-release
profiles are active and point to concrete records under
`records/method_reference/`. The remaining profiles are explicitly
`not_applicable` because no corresponding scientific claim is made.

## Repository Surface

- `paper/` — manuscript source, bibliography, checked-in PDF, build notes, and
  package integrity records.
- `docs/` — method reference documents and public claim boundaries.
- `schemas/` — eleven additive serialized-record contracts, including exact
  review receipts, public claim boundaries, software capability, and exposure.
- `templates/` — project and paper-package starting points.
- `examples/` — one self-contained toy project with a bounded replay.
- `records/` — the non-empty self-application record set for this exact
  candidate.
- `scripts/` — deterministic identity refresh and read-only reference
  validation.
- `tests/` — normal and hostile validator tests.

The two historical case-study snapshots are illustrative only. They are not
validation, comparative evidence, an adoption claim, or a substitute for an
exact source/review/release record.

## Validate

Install the schema dependency, then run from the repository root:

```bash
python -m pip install jsonschema
python -B scripts/refresh_candidate_identity.py --check
python -B scripts/validate_methodology.py
python -B -m unittest discover -s tests -p "test_*.py"
python -O -B -m unittest discover -s tests -p "test_*.py"
```

The validator fails closed when `jsonschema` is unavailable. A passing result
means only that the declared inventory, schemas, identities, references,
digests, language boundaries, and package-integrity checks passed. It does not
establish mathematical truth, reviewer independence, usability, superiority,
adoption, claim-promotion authority, owner identity, or release authority.

See `REPRODUCE.md` and root `README_REVIEWER.md` for the portable command
sequence, optional toy replay, exact detached review receipt, and ordinary
owner-controlled Git distribution boundary. After a substantive edit, only the
author runs the explicit `--write` identity operation; formal review uses
`--check` and never repairs or rewrites candidate bytes. Review success does
not authorize or prove a commit, tag, push, archive, or release.

## Avoid

- Do not describe an agent as an autonomous theorem prover.
- Do not call any result an agent-approved theorem.
- Do not say that finite replay proves an unbounded theorem.
- Do not treat a digest, metadata row, receipt, or validator pass as proof.

## License And Citation

The repository is MIT licensed. `CITATION.cff` describes
`v0.2.0` without asserting a distribution event and names
`v0.1.1-public-draft` as its predecessor baseline. Cite the exact Git version
or commit actually used.
