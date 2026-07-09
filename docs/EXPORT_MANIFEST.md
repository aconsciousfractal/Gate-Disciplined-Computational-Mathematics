# Export Manifest

Repository name:

```text
Gate-Disciplined-Computational-Mathematics
```

Export source:

```text
PAPP v4 internal methodology workbench
```

Public contents:

- the paper draft (`paper/`: LaTeX source, bibliography, built PDF, build
  notes, artifact manifest, SHA256 sums);
- case-study snapshot lock (full pinned commit hashes);
- publication red-team report;
- method documents;
- project templates;
- paper-package template;
- JSON schemas;
- agent protocol descriptions;
- public language guardrails;
- minimal examples;
- smoke-validation script.

Excluded contents:

- private research workspaces;
- unstable engines;
- heavy routes;
- internal logs;
- unfinished project claims;
- source material requiring private paths.

Public-safe status:

```text
published public repository (paper public draft + methodology export)
at https://github.com/aconsciousfractal/Gate-Disciplined-Computational-Mathematics
release tag: v0.1.0-public-draft (2026-07-09)
```

Validation command:

```text
python scripts/validate_methodology.py
```

Next required gate:

```text
archival DOI decision for the paper (and optionally the repository);
release tags/DOIs for the companion case-study packages; keep
CITATION.cff date-released aligned with any future re-release.
```
