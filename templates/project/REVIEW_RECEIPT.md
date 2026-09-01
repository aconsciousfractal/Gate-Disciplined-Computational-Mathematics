# Review Receipt

## Record Spine

- Method version: `v0.2.0`
- Record type: `review_receipt`
- Record ID / review ID / receipt ID: use one identical value
- Lifecycle status: draft / active / hold / superseded / retired
- Project ID:
- Timestamp: ISO 8601 date-time

## Exact Subject References

Record one row per reviewed file. `record_id` must identify the exact bytes at
the locator.

| Record ID | Repository-relative locator | Revision | Digest algorithm | SHA-256 |
| --- | --- | --- | --- | --- |
|  |  |  | `sha256` |  |

## Canonical Subject Manifest

- Member record IDs, in the same order as the rows above:
- Digest algorithm: `sha256`
- Ordering: global POSIX UTF-8 bytewise order of repository-relative locators
- Canonicalization: `json-nfc-utf8-sort-keys-compact-exact-five-field-subject-refs-global-posix-utf8-bytewise-locator-order-v2`
- Canonical subject-list SHA-256:

A digest binds bytes. It does not establish review quality, independence,
truth, claim promotion, or release authority.

## Objective And Method

- Objective:
- Method:

## Included And Excluded Scope

- Included scope:
- Excluded scope:

## Checks

| Check ID | Outcome (`pass`, `fail`, `warning`, `not_applicable`) | Evidence note | Exact candidate evidence locators |
| --- | --- | --- | --- |
| `RT-1` |  | source mismatch |  |
| `RT-2` |  | notation drift |  |
| `RT-3` |  | normalization error |  |
| `RT-4` |  | theorem import abuse |  |
| `RT-5` |  | finite replay overclaim |  |
| `RT-6` |  | numeric precision overclaim |  |
| `RT-7` |  | missing exception |  |
| `RT-8` |  | artifact not reproducible |  |
| `RT-9` |  | code/paper mismatch |  |
| `RT-10` |  | public claim mismatch |  |
| `RT-11` |  | agent excessive agency |  |
| `RT-12` |  | prompt/source injection |  |
| `RT-13` |  | identity drift |  |
| `RT-14` |  | lifecycle overreach |  |
| `RT-15` |  | denominator loss |  |
| `RT-16` |  | authority self-assertion |  |
| `RT-17` |  | event predeclaration |  |
| `RT-18` |  | archive substitution |  |

An evidence note records what the reviewer reports doing; the validator does
not prove that narrative true. Every candidate evidence locator must resolve to
an exact subject of the reviewed candidate. Every ID `RT-1` through `RT-18`
must occur exactly once. Preserve non-applicable checks with outcome
`not_applicable` and a concrete rationale; do not delete them.

## Findings

| Severity | Statement | Exact locator | Disposition (`closed`, `owner_decision_required`, `action_required`, `blocks_release`) |
| --- | --- | --- | --- |
|  |  |  |  |

## Reviewer, Exposure, And Authority

- Identity or role:
- Independence disclosure:
- Authority: advisory only / claim review only
- Authority reference: null; owner authority requires a separate record and
  cannot be carried by this receipt
- Model exposure: same / different / unknown / not applicable
- Person exposure: same / different / unknown / not applicable
- Organization exposure: same / different / unknown / not applicable
- Data exposure: seen / fresh / unknown / not applicable
- Task-material exposure: seen / fresh / unknown / not applicable

## Verdict

- Vocabulary: `papp-review-v0.2`
- Value: pass / pass with actions / revise / fail / hold
- Exact semantics:

A `pass` verdict is compatible only with passing/non-applicable checks and
findings whose disposition is `closed`. A reviewer may require a separate
owner decision, but cannot accept risk on the owner's behalf.

## Claim IDs And Authority Consequence

- Claim IDs governed by this receipt:
- Authority consequence: none / owner decision required / separate release
  gate required

## Non-Claims
