# Claim Levels

PAPP claim levels prevent evidence, replay, certification, theorem import, and
proof from being presented as the same kind of result.

| Level | Name | Meaning | Public status |
| --- | --- | --- | --- |
| `CL0` | Observation | Raw pattern, plot, first output | Internal only |
| `CL1` | Computational evidence | Sweep or experiment with parameters | Public only as bounded evidence |
| `CL2` | Finite replay | Bounded computation with replay path | Public with finite scope |
| `CL3` | Certified finite result | Exact finite enumeration, manifest, checker | Public with certificate scope |
| `CL4` | Theorem import | External theorem used by reference | Public as import |
| `CL5` | Internal theorem | Proved in the paper/project | Public with proof |
| `CL6` | Formal proof | Machine-checked proof artifact | Public with formal artifact |
| `CLB` | Blocked | Missing source, proof, artifact, or contract | Not public as result |
| `CLO` | Proof obligation | Precise missing lemma or bridge | Public only as open obligation |
| `CLN` | Bounded negative | No-hit or negative result under stated bounds | Public if useful and bounded |
| `CLW` | Watch | Interesting but not promotable | Usually internal |
| `CLM` | Metadata | Labels, locks, manifests, source tags | Public as metadata |

## Forbidden Promotions

- `CL1` cannot become theorem because the pattern is convincing.
- `CL2` cannot become theorem without proof.
- `CL3` cannot become theorem unless finite/general scope is closed.
- `CL4` remains theorem import unless the project gives its own proof.
- `CLB` cannot be public-facing except as blocked/open/deferred.
