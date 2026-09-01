# Reproduce The Toy Replay

From the repository root on Windows, Linux, or macOS:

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

Then validate the same-project receipt and release-boundary bindings:

```bash
python scripts/validate_methodology.py
```
