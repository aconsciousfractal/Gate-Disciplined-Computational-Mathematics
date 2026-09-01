# Reproduce And Validate

These commands target the `v0.2.0` versioned candidate. Its predecessor
public baseline is `v0.1.1-public-draft`.

## Requirements

- Python 3.10 or newer on Windows, Linux, or macOS.
- `jsonschema` with Draft 2020-12 support.
- A LaTeX distribution only if rebuilding the manuscript.

Install the required validator dependency:

```bash
python -m pip install jsonschema
```

The reference validator intentionally fails closed with
`PAPP-SCHEMA-002` when `jsonschema` is unavailable. Its fallback emits limited
diagnostics but is explicitly not a conformance result.

## Author-Only Finalization

This is the only workflow that writes candidate bytes. After all substantive
source edits, the author builds the checked-in PDF as described in
`paper/BUILD.md`, then explicitly authors a new candidate identity:

```bash
python -B scripts/refresh_candidate_identity.py --write
```

`--write` refreshes bound source/capability digests, the claim denominator,
manifest, and checksum set. It therefore invalidates every earlier review
receipt. It MUST NOT be run during formal review.

## Seven Read-Only Formal-Review Operations

Run these over one frozen candidate. Operation 7 uses an isolated copy as
specified in `paper/BUILD.md`; it must not overwrite the checked-in PDF.

1. Check the frozen candidate identity without repairing it:

   ```bash
   python -B scripts/refresh_candidate_identity.py --check
   ```

2. Run the hostile suite normally:

   ```bash
   python -B -m unittest discover -s tests -p "test_*.py"
   ```

3. Run the same suite with assertions disabled:

   ```bash
   python -O -B -m unittest discover -s tests -p "test_*.py"
   ```

4. Run the read-only validator normally:

   ```bash
   python -B scripts/validate_methodology.py
   ```

5. Run the read-only validator with assertions disabled:

   ```bash
   python -O -B scripts/validate_methodology.py
   ```

6. Run the bounded toy replay:

   ```bash
   python -B examples/finite_replay_toy/scripts/replay.py
   ```

7. Rebuild the manuscript in an isolated temporary copy. Require every build
   invocation to exit with code 0 and require the LaTeX/BibTeX `.log` and
   `.blg` transcripts to contain zero errors, warnings, undefined
   citations/references, and overfull/underfull boxes. Record any distribution-
   administration messages emitted outside those transcripts separately.
   Compare page count and transcript state; do not copy the rebuilt PDF into
   the frozen candidate.

The suite uses `unittest` methods rather than language-level `assert`, so its
checks remain effective under `python -O`. A successful validator run prints
both a paper-package integrity pass and a PAPP-methodology validation pass;
counts are derived from the candidate instead of being hard-coded here.

All seven formal-review operations are read-only with respect to the frozen
candidate. The hostile suite includes a byte-for-byte check that `--check`
does not repair a stale copy. The validator checks the inventory, Draft 2020-12
schemas, candidate and example records, cross-record/project identity,
semantic profile triggers, exact review subjects, content digests,
private-path and public-language guards, Git LFS pointer absence, and checksum
equations.

## Detached Final Review And Owner Release Boundary

The reviewed candidate is the immutable tuple `P + M + S`: payload, manifest,
and checksum set. A successful final review may create a detached receipt `R`
over that exact globally ordered subject set. `R` remains outside this
repository and cannot grant release authority or prove that a publication
event occurred.

Validate a machine-readable final receipt with:

```text
python -B scripts/validate_methodology.py --external-receipt ../review-sidecar/review_receipt.json
```

The validator requires an active unqualified receipt covering every canonical
subject, the four governed claims, and each normative check `RT-1` through
`RT-18` exactly once. A `pass` permits only `pass` or explicitly justified
`not_applicable` outcomes; any `warning` or `fail` is incompatible with it, and
every finding must be explicitly closed. Passing the command establishes only the closed-world
receipt structure, exact candidate binding, and resolution of cited candidate
locators. It does not establish the truth of an external evidence note,
reviewer identity or independence, or owner authority. The owner then
separately decides whether to commit, tag, archive, push, or release the
unchanged candidate through the normal Git workflow. The command performs none
of those actions. See `README_REVIEWER.md`.

## Toy Replay Boundary

The finite replay is a component of the self-contained `toy-parity-project`.

Expected output:

```text
0:even
1:odd
2:even
3:odd
```

This supports only the two bounded toy claims named in the example receipt and
public boundary. It is not a general parity theorem.

## Paper Build

The validator verifies the exhaustive payload manifest and every entry in
`paper/SHA256SUMS.txt` identically on Windows, Linux, and macOS; no
platform-specific hash command is required. All path lists use global POSIX
UTF-8 bytewise order. The manifest covers the payload, the checksum file covers
payload plus manifest while excluding itself, and a detached external receipt
must cover payload plus both control files.

For an optional manuscript rebuild, follow `paper/BUILD.md`. A fresh PDF need
not be byte-identical because common LaTeX toolchains embed timestamps and
document identifiers. The checksum set binds this exact content-addressed candidate,
not every future local rebuild. Any later mutation requires an author-only
`--write` refresh and invalidates every earlier review receipt.
