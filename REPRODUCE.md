# Reproduce

This repository is methodology-first. Its reproducibility surface is therefore
schema and template validation, not a heavy computational replay.

Recommended checks:

```powershell
# Validate JSON schemas and examples if a JSON validator is installed.
# At minimum, each schema should parse as JSON.
Get-ChildItem -Recurse -Filter *.json | ForEach-Object {
  Get-Content -Raw -LiteralPath $_.FullName | ConvertFrom-Json | Out-Null
}
```

Expected result:

```text
all JSON files parse
```

Paper-specific repositories should add their own `REPRODUCE.md` with exact
commands, expected outputs, runtime notes, and artifact write policy.
