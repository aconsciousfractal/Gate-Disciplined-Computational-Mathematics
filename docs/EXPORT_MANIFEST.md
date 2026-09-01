# Export Manifest

Repository:

```text
Gate-Disciplined-Computational-Mathematics
```

Reader-facing method name:

```text
PAPP Method Reference
```

## Version State

- version: `v0.2.0`;
- intrinsic document status: `versioned_reference`;
- review, owner-authority, and distribution state source: detached event
  records plus exact Git history;
- predecessor public baseline: `v0.1.1-public-draft`, commit
  `8c591454ef62d06fd024c196e002b60f068b2b09`, released 2026-08-03.

The payload does not assert whether a tag, push, release, publication,
migration, or adoption event has occurred. `CITATION.cff` describes the
versioned reference and directs readers to cite the exact version or
commit used.

## Public Contents

- method paper source and build artifacts;
- machine-readable `method_profile.json`;
- method documents and public-language boundaries;
- project and paper-package templates;
- eleven JSON Schemas, including exact review receipts, public claim
  boundaries, software capability, and agent exposure;
- one self-contained toy project split between a core-record folder and its
  finite-replay component;
- a non-empty self-application record set for the method-reference candidate;
- deterministic identity refresh, capability description, hostile tests, and
  read-only reference validator;
- exact historical case-study snapshot lock.

The package manifest exhaustively enumerates every regular public payload file
other than its two declared control files and generated auxiliaries. The
checksum file covers payload plus manifest while excluding its own bytes. All
lists use global POSIX UTF-8 bytewise order. Any external receipt must remain
detached and cover payload, manifest, and checksum exactly. Its validator
checks closed-world structure, exact candidate binding, and cited candidate
locators, not external evidence truth or reviewer authority. It cannot
authorize or attest a release. A later owner decision
and ordinary Git commit, tag, archive, and public locator remain outside the
reviewed candidate and do not rewrite its manifest.

## Excluded Contents

- private workspaces, paths, logs, identities, and outcomes;
- private evaluation receipts and participant material;
- unstable engines and unfinished project claims;
- any claim that internal tests establish usability, superiority, independent
  adoption, error reduction, burden reduction, or release readiness.

## Validation

From the repository root:

```text
python -B scripts/refresh_candidate_identity.py --check
python -B scripts/validate_methodology.py
python -B -m unittest discover -s tests -p "test_*.py"
python -O -B -m unittest discover -s tests -p "test_*.py"
```

The validator is read-only. Full Draft 2020-12 validation requires the
`jsonschema` package. If schema validation is unavailable, a fallback emits
limited diagnostics but the result is `DEGRADED_NOT_CONFORMANCE` and exits
nonzero. The validator can check the binding of an exact detached review
receipt, while any owner or distribution event remains separate from the
payload.

An archival DOI, tag, or release date, if any, must be established from its
external distribution record rather than inferred from this manifest.
