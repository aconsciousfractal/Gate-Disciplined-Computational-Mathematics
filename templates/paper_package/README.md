# PAPP Paper Package Template

Use this folder as the shape of a reviewer-ready paper companion package.
For a `v0.2.0` package, declare the method profile, record spine,
activated conditional profiles, trusted base, release-evidence chain, and
authority state. A release-evidence record preserves lineage; it does not by
itself establish build quality, security, or release readiness.

Minimum required files:

- `README.md`
- `README_REVIEWER.md`
- `REPRODUCE.md`
- `docs/CLAIM_LEDGER.md`
- `docs/SOURCE_LOCK.md`
- `docs/RED_TEAM_REPORT.md`
- `docs/REVIEW_RECEIPT.md`
- `docs/PUBLIC_CLAIM_BOUNDARY.md`

Add `scripts/`, `data/`, `results/`, `certified/`, and `tests/` when the paper
has executable or certified artifacts.
