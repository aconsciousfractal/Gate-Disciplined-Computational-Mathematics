# Paper Package Standard

A PAPP paper package should be understandable without private project context.

```text
paper-package/
+-- README.md
+-- README_REVIEWER.md
+-- REPRODUCE.md
+-- CITATION.cff
+-- LICENSE
+-- method_profile.json
+-- paper/
+-- docs/
|   +-- CLAIM_LEDGER.md
|   +-- SOURCE_LOCK.md
|   +-- NORMALIZATION_LOCK.md
|   +-- PROOF_OBLIGATIONS.md
|   +-- NEGATIVE_RESULTS_ATLAS.md
|   +-- RED_TEAM_REPORT.md
|   +-- REVIEW_RECEIPT.md
|   +-- PUBLIC_CLAIM_BOUNDARY.md
|   +-- PAPER_TO_ENGINE_TRACEABILITY.md
+-- certified/
+-- scripts/
+-- data/
+-- results/
+-- tests/
```

Only directories and records triggered by actual claims are required.

## Reviewer Path

1. Read the reviewer guide and method/profile identity.
2. Inspect central claim rows, scope, denominator, knowledge status, and
   ceiling.
3. Match the exact source, work, production, artifact, statement,
   applicability, and claim identifiers for load-bearing support.
4. Run the declared reproduce commands.
5. Inspect the exact review receipt and its exclusions.
6. Check blocked or bounded claims before quoting the work publicly.

## Certificate And Trusted Base

When a certificate is load-bearing, the package identifies the governed claim,
certificate scope, checker, checker revision, and trusted base. This crosswalk
makes dependencies inspectable; it does not automatically validate the proof.

## Review-To-Release Custody

When distribution integrity is claimed, keep the stable payload contract
separate from review receipts, owner decisions, and resulting Git or archive
events. Bind those external records to an exact content identity. Custody and
lineage do not imply build quality, security, scientific truth, or owner
authority.

For an exhaustive package, separate payload from identity controls. Let (P)
be the selected regular payload, (M) the manifest, and (S) the checksum
file. The manifest hashes exactly (P); the checksum file hashes
(P \cup \{M\}) while excluding itself. Every locator list uses global POSIX
UTF-8 bytewise order. A detached review receipt (R) binds
(P \cup \{M,S\}). R remains outside P. The manifest records only the stable
distribution contract and is never rewritten to embed later review, authority,
or distribution state. This avoids circular self-hashing and post-review
identity changes.

The validator accepts R as an explicit external input and rejects controls
inside P, digest or identity replay, noncanonical order, incomplete subject
coverage, incomplete or non-normative `RT-1` through `RT-18` coverage, any
warning or failed check under an unqualified pass, and any non-closed finding. A passing receipt
does not authorize release. The owner separately decides whether to commit,
tag, archive, push, or publish the unchanged candidate through the normal Git
workflow. Validation is read-only and performs none of those actions.

A package produced or materially reviewed by agents also activates
`agent_exposure`, even when no freshness or independence claim is made.
Software behavior used as claim support activates `software_capability`.
Marking either profile `not_applicable` does not erase an observable trigger.
