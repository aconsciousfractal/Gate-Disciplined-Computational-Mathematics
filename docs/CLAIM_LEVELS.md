# Claim Levels

PAPP claim levels prevent evidence, replay, certification, theorem import, and
proof from being presented as the same kind of result.

| Level | Schema ID | Name | Meaning | Public status |
| --- | --- | --- | --- | --- |
| `CL0` | `CL0_observation` | Observation | Raw pattern, plot, first output | Internal only |
| `CL1` | `CL1_computational_evidence` | Computational evidence | Sweep or experiment with parameters | Public only as bounded evidence |
| `CL2` | `CL2_finite_replay` | Finite replay | Bounded computation with replay path | Public with finite scope |
| `CL3` | `CL3_certified_finite_result` | Certified finite result | Exact finite enumeration, manifest, checker | Public with certificate scope |
| `CL4` | `CL4_theorem_import` | Theorem import | External theorem used by reference | Public as import |
| `CL5` | `CL5_internal_theorem` | Internal theorem | Proved in the paper/project | Public with proof |
| `CL6` | `CL6_formal_proof` | Formal proof | Machine-checked proof artifact | Public with formal artifact |
| `CLB` | `CLB_blocked` | Blocked | Missing source, proof, artifact, or contract | Not public as result |
| `CLO` | `CLO_obligation` | Proof obligation | Precise missing lemma or bridge | Public only as open obligation |
| `CLN` | `CLN_bounded_negative` | Bounded negative | No-hit or negative result under stated bounds | Public if useful and bounded |
| `CLW` | `CLW_watch` | Watch | Interesting but not promotable | Usually internal |
| `CLM` | `CLM_metadata` | Metadata | Labels, locks, manifests, source tags | Public as metadata |

## Forbidden Promotions

- `CL1` cannot become theorem because the pattern is convincing.
- `CL2` cannot become theorem without proof.
- `CL3` cannot become theorem unless finite/general scope is closed.
- `CL4` remains theorem import unless the project gives its own proof.
- `CLB` cannot be public-facing except as blocked/open/deferred.
