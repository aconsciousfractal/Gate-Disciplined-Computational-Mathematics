# Paper Package Standard

A PAPP paper package should be understandable without private project context.

Recommended structure:

```text
paper-package/
+-- README.md
+-- README_REVIEWER.md
+-- REPRODUCE.md
+-- CITATION.cff
+-- LICENSE
+-- paper/
+-- docs/
|   +-- CLAIM_LEDGER.md
|   +-- SOURCE_LOCK.md
|   +-- NORMALIZATION_LOCK.md
|   +-- PROOF_OBLIGATIONS.md
|   +-- NEGATIVE_RESULTS_ATLAS.md
|   +-- RED_TEAM_REPORT.md
|   +-- PUBLIC_CLAIM_BOUNDARY.md
|   +-- PAPER_TO_ENGINE_TRACEABILITY.md
+-- certified/
+-- scripts/
+-- data/
+-- results/
+-- tests/
```

Minimum reviewer path:

1. Read `README_REVIEWER.md`.
2. Inspect the main claim rows in `CLAIM_LEDGER.md`.
3. Run the commands in `REPRODUCE.md`.
4. Check blocked or bounded claims before quoting the work publicly.
