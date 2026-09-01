# Claim Ledger

## Record Spine

- Method version: `v0.2.0`
- Record type: `claim_ledger`
- Record ID:
- Lifecycle status: draft / active / hold / superseded / retired
- Project ID:
- Paper ID, if applicable:

Create one row or structured block per claim with every field below.

## Claim Contract

- Claim ID:
- Statement ID:
- Statement:
- Scope domain:
- Scope bounds:
- Assumptions:
- Exclusions:
- Scope version / applicability ID:
- Denominator declared: true / false
- Denominator unit:
- Denominator value, or null when undeclared:
- Knowledge status: known supported / known unsupported / unknown / not applicable
- Claim level:
- Claim ceiling:
- Support ceiling:
- Status: draft / active / promoted / blocked / retired

Claim ceiling and support ceiling are independent. For positive evidence levels,
the claim level may exceed neither ceiling. Do not force the two ceilings to be
equal.

## Support References

| Record ID | Relation (`supports`, `contradicts`, `qualifies`, `imports`, `reviews`, `executes`) | Support ceiling | Exact scope note |
| --- | --- | --- | --- |
|  |  |  |  |

A known-supported positive claim needs at least one positive support relation
that reaches the claim level.

## Defeaters, Public Language, Review, And Authority

- Defeaters or blockers:
- Public language allowed:
- Public language requiring qualification:
- Public language forbidden:
- Exact review receipt IDs:
- Authority reference: non-null only for a real authority record
- Promotion authority: owner required / human reviewer required / not applicable

`unknown` is a first-class state. Promotion requires known-supported status,
positive support, exact review, and a resolved human authority reference.
