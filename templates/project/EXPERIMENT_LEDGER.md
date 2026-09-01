# Experiment Ledger

## Record Spine

- Method version: `v0.2.0`
- Record type: `experiment_ledger`
- Record ID:
- Lifecycle status: draft / active / hold / superseded / retired
- Project ID:

| Experiment ID | Route ID | Claim IDs | Evidence class | Knowledge status | Denominator | Status | Replay command |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E1 |  |  | observation / computational evidence / finite replay | unknown | declare unit and value, or why unavailable | inconclusive |  |

Allowed status values are `pass`, `fail`, `partial`, and `inconclusive`.
The experiment ledger does not serialize theorem imports, internal theorems,
formal proofs, or certified finite results as experiment evidence classes.
