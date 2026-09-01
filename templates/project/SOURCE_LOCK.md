# Source Lock

## Record Spine

- Method version: `v0.2.0`
- Record type: `source_lock`
- Record ID:
- Lifecycle status: draft / active / hold / superseded / retired
- Source-lock ID:
- Project ID:

## Source Statement And Interpretation

- Source statement:
- Exact quote or formula:
- Primary source:
- Secondary sources:
- Original notation:
- Project notation:
- Parameter ranges:
- Excluded cases:
- Normalization choices:
- Theorem imports allowed:
- Theorem imports not allowed:
- What is not claimed:

## Lifecycle, Observation, And Support Credit

- Source lifecycle: current / unknown / non-current / withdrawn / superseded
- Observed at: ISO 8601 date-time
- As of: ISO 8601 date-time
- Support credit: allowed / blocked / not applicable
- Citation:
- License:

Unknown, non-current, withdrawn, or superseded lifecycle blocks support credit.
It does not establish that the source statement is false.

## Exact Locator And Digest

- Locator:
- Revision:
- Digest algorithm: `sha256`
- SHA-256:
- Digest subject: `source_statement_utf8` / `external_artifact`

## Typed Provenance Spine

Materialize every load-bearing node; do not create empty stand-ins.

| Logical node | Exact ID |
| --- | --- |
| source |  |
| work |  |
| production |  |
| artifact |  |
| statement |  |
| applicability |  |
| claim |  |

This binds `source -> work -> production -> artifact -> statement ->
applicability -> claim`.

## Typed Relations

| Relation ID | Type | Target ID | Scope |
| --- | --- | --- | --- |
|  | supports / applies_to / derived_from / reviews / packages / executes / supersedes |  |  |
