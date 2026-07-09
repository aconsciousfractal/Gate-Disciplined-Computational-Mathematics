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
standalone local repository including the companion paper draft;
remote publication pending
```

Validation command:

```text
python scripts/validate_methodology.py
```

Next required gate:

```text
manual remote publication review; at actual release, update
CITATION.cff date-released to the real release date and record the
remote URL and tag here.
```
