# PAPP Research Protocol

## Status

This document describes version `v0.2.0` of the PAPP Method Reference. Its
intrinsic status is `versioned_reference`; review outcome, owner
authority, and distribution events are external records bound to an exact Git
identity. This revision keeps an exact detached review receipt separate from
ordinary owner-controlled Git decisions and never rewrites payload bytes to
embed a later event. The predecessor public baseline
`v0.1.1-public-draft` already organizes work through linked artifacts and
ledgers; v0.2.0 makes their common record spine and conditional profiles
explicit.

## Record Spine

Every record declaring `method_version: v0.2.0` identifies:

- its record type and stable record ID;
- its lifecycle status;
- typed relations to the records it derives from, supports, applies to,
  reviews, packages, executes, or supersedes when those relations are
  load-bearing.

The logical spine is `source -> work -> production -> artifact -> statement ->
applicability -> claim`. Statement, applicability, and claim are always
materialized. Source, work, production, and artifact are materialized when
load-bearing; absent triggers are declared `not_applicable` at the profile
boundary rather than represented by empty records. Logical entities are
mapped into the eleven serialized record contracts; they do not each require a
standalone schema.

## Gates And Artifacts

PAPP uses a sequence of gates. Each gate produces an inspectable artifact or a
recorded stop. A step with no artifact or explicit disposition is not a
completed gate.

```text
0. Problem Intake
1. Source Lock
2. Normalization Lock
3. Literature Map
4. Route Plan
5. Experiment Plan
6. Candidate Generation
7. Finite Replay / Exact Replay
8. Certificate Build
9. Proof Obligation Extraction
10. Negative Audit
11. Red Team
12. Claim Promotion
13. Paper Package
14. Engine Migration
15. Public Claim Boundary
16. Release / Archive
```

The sequence is a control flow, not a promise that every project reaches the
last gate. Blocked, negative, unknown, retired, and archived outcomes remain
valid recorded outcomes.

## Core Contract

The core applies to every record that opts into `v0.2.0`:

1. use the record spine;
2. preserve `unknown` and an explicit claim ceiling rather than promoting by
   omission;
3. keep scope, bounds, exclusions, denominator, knowledge status, claim level,
   and claim ceiling distinct;
4. bind a review receipt to its exact subject, scope, exclusions, verdict,
   reviewer role, exposure, all normative checks `RT-1` through `RT-18`
   exactly once, and resolvable candidate evidence locators; keep owner
   authority in a separate record. An unqualified pass admits no warning or
   failed check.

A digest binds bytes. It does not establish review quality, independence,
truth, or validity.

## Core And Conditional Profiles

Profiles activate only when a claim creates the corresponding risk:

| Profile ID | Trigger | Required control |
| --- | --- | --- |
| `core` | every v0.2 record | typed spine; scoped claims; exact review; separated human authority |
| `source_provenance` | source, work, production, or artifact identity is load-bearing | bind the full source-to-claim chain, exact locator/digest, lifecycle, and custody |
| `replay` | a public claim relies on computational replay | bind command, environment, bounds, denominator, and evidence |
| `certificate` | a certificate or checker is load-bearing | crosswalk claim, certificate scope, checker, and trusted base |
| `theorem_import` | a public claim imports an external theorem | bind theorem identity, hypotheses, scope mapping, and citation |
| `formal_proof` | a public claim relies on a machine-checked proof | bind proof artifact, checker, revision, and trusted base |
| `negative_route` | a route closes, blocks, retires, or may reopen | preserve terminal state, residual positive information, and human reopen authority |
| `agent_exposure` | an agent materially produces or reviews governed work | record material roles, inputs/outputs, authority, and model/person/organization/data/task exposure without inferring independence |
| `software_capability` | executable software behavior is claimed | identify component, entry point, revision, operations, runtime, diagnostics, and execution evidence |
| `public_release` | a public audience, version, tag, or archive is proposed | bind artifact set, build, review, authority, and public boundary states |

Unknown or non-current source lifecycle blocks support credit in the v0.2.0
profile. It does not determine whether the source statement is true.

## Authority

Agents may propose records, execute declared checks, report findings, and
prepare handoffs. Claim promotion, profile adoption, reopening a terminal
route, and release require the declared human authority. Candidate files and
review receipts cannot designate their own release authority. A red-team pass
is advisory evidence, not release authority; the owner separately decides
whether to release the unchanged reviewed candidate through the normal Git
workflow.

## Minimum Reviewer-Ready Package

A package should contain:

- `README.md` and `README_REVIEWER.md`;
- `REPRODUCE.md`;
- source, route, experiment, and claim records appropriate to its claims;
- a red-team report and exact review receipt;
- a public claim boundary;
- replay scripts or exact instructions when computation is load-bearing;
- the conditional-profile records triggered by its public claims.

The minimum is claim-triggered. A project must not manufacture empty profile
records merely to resemble a complete package.
