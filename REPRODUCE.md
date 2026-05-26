# Reproduce

This repository is methodology-first. Its reproducibility surface is therefore
schema and template validation, not a heavy computational replay.

Recommended checks:

```bash
python scripts/validate_methodology.py
```

Expected result:

```text
papp-methodology validation: pass
```

Paper-specific repositories should add their own `REPRODUCE.md` with exact
commands, expected outputs, runtime notes, and artifact write policy.

Optional toy replay:

```bash
python examples/finite_replay_toy/scripts/replay.py
```

Expected output:

```text
0:even
1:odd
2:even
3:odd
```
