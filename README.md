# Gate-Disciplined Computational Mathematics

Companion repository for the paper "Gate-Disciplined Computational
Mathematics: A Provenance-First Protocol for Claim-Safe Research Artifacts"
(public draft in `paper/`) and home of the public PAPP Methodology export.

PAPP Methodology is a public, reusable protocol for gate-disciplined
computational research.

It is designed for projects where computation, literature, certificates,
experiments, and prose must remain connected by explicit provenance. The core
idea is simple:

```text
problem -> source lock -> experiment ledger -> claim ledger -> red team
        -> reproducible package -> public claim boundary
```

PAPP Methodology is not a proof authority, not a generic AI wrapper, and not a
dump of a private research workbench. It is a public standard for making
computational research easier to audit, reproduce, review, and publish.

## Contents

- `paper/` - the paper (public draft: LaTeX source, bibliography, built PDF, build notes).
- `docs/` - public method documents.
- `templates/` - project and paper-package templates.
- `schemas/` - JSON schemas for core ledgers and reports.
- `agents/` - protocol descriptions for schema-first research agents.
- `examples/` - minimal standalone examples.
- `scripts/` - validation utilities for the public methodology export.

The agent and red-team materials in this repository are normative public
protocols, schemas, and examples. They are not agent records, private-project
logs, or authority to promote mathematical claims.

## Paper

The paper is included as a public draft in `paper/` (LaTeX source,
bibliography, built PDF); see `paper/README.md` for status and claim
boundary, and `paper/BUILD.md` to rebuild the PDF. To cite it, use the
`preferred-citation` entry in `CITATION.cff`.

## Start Here

1. Read `docs/RESEARCH_PROTOCOL.md`.
2. Choose the template in `templates/project/`.
3. Fill `PROBLEM_INTAKE.md`, `SOURCE_LOCK.md`, and `ROUTE_PLAN.md`.
4. Record experiments in `EXPERIMENT_LEDGER.md`.
5. Track claim status in `CLAIM_LEDGER.md`.
6. Run the red-team checklist before public claims are made.

## Validate

The validator is a smoke check: required files, required JSON keys,
selected enums, and public-language patterns. It is not a full JSON Schema
(Draft 2020-12) validator. Run:

```bash
python scripts/validate_methodology.py
```

Expected result:

```text
paper-package integrity: pass (6 files)
papp-methodology validation: pass (18 JSON files, 9 templates, 9 example files)
```

## Public Language

Use:

```text
guarded, provenance-first computational research workflow
```

Avoid:

```text
ungated automatic proof authority
agent-approved theorem
bounded replay alone establishes a general theorem
```

## Status

This export is the self-contained public-methodology package for PAPP v4. It
contains methodology, templates, schemas, gate language, examples, validation
code, and the companion paper draft. No private path or undistributed project
workspace is required to read or validate it.
