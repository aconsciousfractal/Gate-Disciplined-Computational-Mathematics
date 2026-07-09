# Case-Study Snapshot Lock

Date: 2026-07-09

This document pins the exact evidence snapshot used by the paper in
`paper/` for its two primary case studies. The paper cites the short
commit hashes; this lock records the full hashes and the verification
scope, so the snapshot is auditable independently of any later history in
the case-study repositories.

## Pinned Snapshots

| Case study | Repository | Pinned commit (full) | Short |
| --- | --- | --- | --- |
| C/F Bridge and Atlas | `https://github.com/aconsciousfractal/C-F_Bridge_and_Atlas` | `5b22955a2162df81a0f04c8571655533d1a692cf` | `5b22955` |
| The 24-Meet of Lo Shu and Dürer | `https://github.com/aconsciousfractal/The-24-Meet-of-Lo-Shu-and-Durer` | `0de35801a4b1f2d0d48a9ffb84271916f694f893` | `0de3580` |

## Replay Claims At The Pins

These are the replay claims the paper relies on, exactly as recorded at
the pinned commits:

- C/F Bridge and Atlas at `5b22955...`: the package's all-in-one
  reproducibility script returned exit code 0. This is a bounded
  finite-replay claim (schema, coefficient, and count checks), not a
  theorem-transfer proof.
- The 24-Meet at `0de3580...`: the package's all-in-one reproducibility
  script returned exit code 0 and 141 tests passed at the pin. Later
  public commits added further tests; those postdate this snapshot and are
  not part of the paper's evidence.

## Verification Status (2026-07-09)

- Both pinned commits verified as ancestors of the public `origin/main`
  heads (`git merge-base --is-ancestor`) on 2026-07-09.
- Both repository URLs verified live on 2026-07-09.
- Release tags: neither case-study repository has release tags yet;
  archival DOIs are pending. This matches the paper's availability
  section ("tag/DOI pending").
- The replay commands were executed at the pins during the paper's
  internal review; they were not re-executed at the time this lock file
  was written.

## Scope Boundary

This lock pins evidence identity (which commits the paper talks about).
It does not upgrade any claim: replay status remains bounded finite
replay, and the mathematical claim levels remain those recorded inside
each case-study package.
