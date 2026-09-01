# Toy Parity Project Records

This folder contains the core and release-boundary records for the
self-contained `toy-parity-project`. The finite replay component lives in
`../finite_replay_toy/` but uses the same project ID.

The record flow is:

```text
source -> work -> production -> artifact -> statement -> applicability -> claim
                                          -> exact review -> public boundary
                                          -> pending release gate
```

`TOY-C001` and `FRT-C001` are both bounded to the four declared inputs. The
claim review is complete within its stated scope. External release review is
still pending and release authority is not granted.
