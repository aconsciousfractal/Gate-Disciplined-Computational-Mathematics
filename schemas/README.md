# Serialized Record Contracts

The `v0.2.0` public surface contains eleven JSON Schemas:

1. `problem_intake.schema.json`
2. `source_lock.schema.json`
3. `route_plan.schema.json`
4. `experiment_ledger.schema.json`
5. `claim_ledger.schema.json`
6. `red_team_report.schema.json`
7. `review_receipt.schema.json`
8. `public_claim_boundary.schema.json`
9. `paper_package_manifest.schema.json`
10. `software_capability.schema.json`
11. `agent_exposure.schema.json`

These are serialized-record contracts, not one schema per logical entity. The
logical work, source, production, artifact, statement, applicability, claim,
review, authority, and release entities are mapped to these contracts in
`../method_profile.json`.

The package manifest is a content-addressed candidate snapshot with a stable
distribution contract and no embedded mutable event state. An exact review
receipt is a detached, closed-world binding control: it does not become a
payload member, rewrite reviewed bytes, authenticate the reviewer, prove an
external evidence note, grant release authority, or attest a publication
event. Its candidate evidence locators must resolve to exact review subjects.
Its checks cover the normative `RT-1` through `RT-18` catalog exactly once;
an unqualified pass allows only `pass` and explicitly justified
`not_applicable` outcomes.
Owner decisions and ordinary Git/distribution history remain separate.

The v0.2.0 changes are additive for the general method records: legacy instances
that do not opt into `method_version: v0.2.0` remain schema-valid and
unknown extension fields remain allowed for compatibility. The review receipt
is a closed-world contract so undeclared semantic additions cannot change its
meaning. Cross-record identity, same-project resolution, exact byte binding,
ceiling compatibility, verdict semantics, distribution-contract integrity, semantic
profile triggers, non-vacuous candidate claims, agent/capability exposure,
lifecycle chronology, and exact public-tree custody equations are enforced by
`../scripts/validate_methodology.py` and its hostile tests.

Full conformance requires Draft 2020-12 validation through `jsonschema`. The
reference validator fails closed when that dependency is unavailable.
