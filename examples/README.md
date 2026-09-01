# Self-Contained Toy Project

The example surface is one project, `toy-parity-project`, split across two
folders:

- `minimal_project/` contains the core records, exact review receipt, public
  boundary, candidate release manifest, and validator capability record.
- `finite_replay_toy/` contains the replay component, its experiment and claim
  records, and the deterministic script.

The package binds both toy claims (`TOY-C001` and `FRT-C001`) to the same
project, receipt, artifact set, and public boundary. It is illustrative only;
it is not a mathematical result, method validation, usability evidence,
independent replication, adoption evidence, or release authority.

Run from the repository root:

```bash
python scripts/validate_methodology.py
python examples/finite_replay_toy/scripts/replay.py
```
