# Red Team Standard

PAPP red team is mathematical, computational, artifact-level, public-facing,
and agentic. It is not only AI-safety review.

| ID | Name | Question |
| --- | --- | --- |
| `RT-1` | source mismatch | Is the statement really the one in the source? |
| `RT-2` | notation drift | Did project notation change meaning? |
| `RT-3` | normalization error | Are signs, scales, branches, gauges, and indexing locked? |
| `RT-4` | theorem import abuse | Is an external theorem used outside hypotheses? |
| `RT-5` | finite replay overclaim | Is a finite test presented as a theorem? |
| `RT-6` | numeric precision overclaim | Is numerical precision treated as certification? |
| `RT-7` | missing exception | Are boundary, degenerate, or excluded cases handled? |
| `RT-8` | artifact not reproducible | Does the replay actually produce the artifact? |
| `RT-9` | code/paper mismatch | Do code, tables, and paper agree? |
| `RT-10` | public claim mismatch | Is public language broader than the claim ledger? |
| `RT-11` | agent excessive agency | Can an agent execute or promote without a gate? |
| `RT-12` | prompt/source injection | Can untrusted text or artifacts steer behavior? |

Publication is blocked when a theorem-level claim lacks support, a finite
replay is written as a theorem, a source lock is missing for a central formula,
paper claims cannot be matched to artifacts, or public language overclaims.
