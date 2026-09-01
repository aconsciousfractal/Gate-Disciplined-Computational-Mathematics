# Claim Levels And Orthogonal Status Axes

The claim-level identifiers are unchanged from the released baseline.

| Level | Schema ID | Name | Meaning | Public status |
| --- | --- | --- | --- | --- |
| `CL0` | `CL0_observation` | Observation | Raw pattern, plot, first output | Internal only |
| `CL1` | `CL1_computational_evidence` | Computational evidence | Sweep or experiment with parameters | Public only as bounded evidence |
| `CL2` | `CL2_finite_replay` | Finite replay | Bounded computation with replay path | Public with finite scope |
| `CL3` | `CL3_certified_finite_result` | Certified finite result | Exact finite enumeration, manifest, checker | Public with certificate scope |
| `CL4` | `CL4_theorem_import` | Theorem import | External theorem used by reference | Public as import |
| `CL5` | `CL5_internal_theorem` | Internal theorem | Proved in the paper or package | Public with proof |
| `CL6` | `CL6_formal_proof` | Formal proof | Machine-checked proof artifact | Public with formal artifact |
| `CLB` | `CLB_blocked` | Blocked | Missing source, proof, artifact, or contract | Not public as a result |
| `CLO` | `CLO_obligation` | Proof obligation | Precise missing lemma or bridge | Public only as an open obligation |
| `CLN` | `CLN_bounded_negative` | Bounded negative | No-hit or negative result under stated bounds | Public if useful and bounded |
| `CLW` | `CLW_watch` | Watch | Interesting but not promotable | Usually internal |
| `CLM` | `CLM_metadata` | Metadata | Labels, locks, manifests, source tags | Public as metadata |

## Five Separate Questions

For each draft claim, record separately:

1. What is the statement and its scope, bounds, and exclusions?
2. What denominator makes a count or rate interpretable?
3. Is the current knowledge status `known_supported`, `known_unsupported`,
   `unknown`, or `not_applicable`?
4. What evidence level is currently supported?
5. What is the maximum permitted claim level until another gate is satisfied?

These fields are not interchangeable. A `pass` badge, a high count, or a
present artifact cannot substitute for scope, denominator, knowledge status,
or claim ceiling.

## Forbidden Promotions

- `unknown` cannot become supported because a field was omitted.
- `CL1` cannot become a theorem because a pattern is convincing.
- `CL2` cannot become a theorem without proof.
- `CL3` cannot become a general theorem unless the finite/general gap is
  closed.
- `CL4` remains a theorem import unless the project supplies its own proof.
- `CLB` cannot become public-facing except as blocked, open, or deferred.
- A digest, metadata row, review receipt, or release record cannot promote a
  mathematical claim by itself.
- Heterogeneous evidence is not scalarized into an authority score or an
  automatic adoption decision.
