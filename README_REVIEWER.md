# Reviewer entry point

This repository contains the `v0.2.0` versioned subject defined by
its exact manifest and checksum controls. Its payload does not record current
review, owner-authority, commit, push, tag, archive, publication, or release
state. Determine those facts from detached records and the exact Git history.

## Reproduce the frozen candidate

From the repository root, run:

```text
python -B scripts/refresh_candidate_identity.py --check
python -B scripts/validate_methodology.py
python -B -m unittest discover -s tests -p "test_*.py" -v
python -O -B -m unittest discover -s tests -p "test_*.py" -v
python -B examples/finite_replay_toy/scripts/replay.py
```

The first command is read-only. It confirms that the manifest, checksum set,
and canonical review-subject digest match the current bytes.

## Review subject

The exact subject is the globally ordered set declared by
`paper/paper_package_manifest.json`:

1. every deterministic public payload file `P`;
2. the manifest `M`;
3. `paper/SHA256SUMS.txt` as checksum control `S`.

Use repository-relative POSIX paths and the declared UTF-8 bytewise ordering.
Do not review only the manuscript or only the tracked files.

## Detached final receipt

If a machine-readable receipt is produced, keep it outside this repository and
validate it with:

```text
python -B scripts/validate_methodology.py --external-receipt ../review-sidecar/review_receipt.json
```

The receipt must cover the complete `P+M+S` subject, the four governed public
claims, every normative check `RT-1` through `RT-18` exactly once, findings,
reviewer exposure, and an unqualified verdict. Each check cites at least one
locator in the exact candidate and may describe external execution only in an
`evidence_note`; `not_applicable` requires an explicit rationale. A `pass`
receipt permits only `pass` and `not_applicable` check outcomes, never
`warning` or `fail`. The validator checks
the closed-world receipt structure, candidate binding, and those candidate
locators. It cannot verify the truth of an evidence note, authenticate the
reviewer, establish independence, decide scientific truth, grant release
authority, or prove that a publication event occurred.

## What to report

Report separately:

- manuscript coherence and claim ceilings;
- schema, semantic, test, and build failures;
- manifest, checksum, or review-subject drift;
- public/private boundary violations;
- missing evidence or unsupported novelty, effectiveness, usability,
  superiority, adoption, or independence claims; and
- whether the candidate is suitable for an owner release decision.

The owner evaluates the report separately. Any commit, tag, push, archive, or
release is an external Git/distribution event and does not rewrite the reviewed
payload.
