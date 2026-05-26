# Research Protocol

PAPP Methodology uses a sequence of gates. Each gate produces an artifact.
If a step produces no artifact, it is not part of the protocol.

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

## Minimum Public Package

A public or reviewer-ready package should contain:

- `README.md`
- `README_REVIEWER.md`
- `REPRODUCE.md`
- `docs/CLAIM_LEDGER.md`
- `docs/SOURCE_LOCK.md`
- `docs/RED_TEAM_REPORT.md`
- `docs/PUBLIC_CLAIM_BOUNDARY.md`
- replay scripts or exact instructions, when computation is part of the claim.

## Core Rule

Finite replay, certified finite result, theorem import, and theorem are
different claim levels. A public package must not collapse them into the single
word "result".
