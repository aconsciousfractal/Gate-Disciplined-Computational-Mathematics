# Red Team Standard

PAPP red team is mathematical, computational, artifact-level, public-facing,
and agentic. It is not only AI-safety review, and its verdict is not proof or
release authority.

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
| `RT-11` | agent excessive agency | Can an agent execute, promote, reopen, or release without its gate? |
| `RT-12` | prompt/source injection | Can untrusted text or artifacts steer behavior? |
| `RT-13` | identity drift | Do version, subject, digest, and record references identify the same object? |
| `RT-14` | lifecycle overreach | Is source currentness being confused with truth? |
| `RT-15` | denominator loss | Is a count or rate reported without its declared denominator? |
| `RT-16` | authority self-assertion | Does the candidate or sidecar choose the key that is then treated as owner authority? |
| `RT-17` | event predeclaration | Is a release declaration created before the commit, annotated tag, archive, or other claimed event exists? |
| `RT-18` | archive substitution | Is the release archive distinct from the controls, an uncompressed tar, and exact in reviewed file set and bytes? |

This table is the normative receipt catalog. Every `v0.2.0` review
receipt MUST contain each ID `RT-1` through `RT-18` exactly once. A check that
does not apply remains present with outcome `not_applicable`, an explicit
rationale in `evidence_note`, and at least one exact candidate evidence
locator. An unqualified `pass` permits only `pass` and `not_applicable`; a
`warning` remains unresolved and therefore cannot coexist with `pass`.

## Exact Receipt

Every load-bearing review in `v0.2.0` has a separate receipt containing:

- exact subject paths and a SHA-256 binding;
- included scope and explicit exclusions;
- verdict and findings;
- governed claim IDs;
- reviewer role and authority;
- model, person, organization, data, and task-material exposure as five
  separate axes;
- the authority consequence of the verdict.

Schema and semantic validation enforce complete catalog coverage and reject
unknown or duplicate check IDs. They do not prove that the reported inspection
or execution in an evidence note actually occurred.

A digest establishes custody of bytes only. Exposure metadata describes
genealogy; it does not prove independence.

## Publication Blocks

The release gate is blocked when a theorem-level claim lacks support, a finite
replay is written as a theorem, a central source or denominator is missing,
paper claims cannot be matched to artifacts, public language exceeds the
claim boundary, private material leaks, the final receipt does not cover the
exact candidate, or the owner has not issued a separate release decision.

The report field `blocked_publication` is narrower: it records whether this
report contains an unresolved report-level block. `false` does not grant claim
promotion, publication, or release; those remain separate human-authority
transitions.

A cryptographic signature proves key possession over the signed bytes. It does
not by itself prove the signer's identity, review quality, truthful time,
remote publication, or one-time authorization consumption.
