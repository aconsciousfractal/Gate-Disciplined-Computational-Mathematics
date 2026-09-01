# Changelog

## v0.2.0

Review, owner authority, and distribution state are external to this payload
and are not asserted by the heading. The predecessor
public baseline is `v0.1.1-public-draft` at commit
`8c591454ef62d06fd024c196e002b60f068b2b09`.

This version:

- makes the shared record spine explicit while preserving the existing
  claim-level identifiers;
- separates claim scope, denominator, knowledge status, and claim ceiling;
- adds an exact closed-world review receipt for subject, scope, exclusions,
  verdict, reviewer role/exposure, and resolvable candidate evidence locators;
- freezes the normative `RT-1` through `RT-18` receipt catalog, requires each
  check exactly once, and rejects warnings under an unqualified pass;
- freezes the exact profile catalog: `core`, `source_provenance`, `replay`,
  `certificate`, `theorem_import`, `formal_proof`, `negative_route`,
  `agent_exposure`, `software_capability`, and `public_release`;
- records software capability identity separately from evidence of execution;
- self-applies the method through non-empty claim, source, route, production,
  boundary, agent-exposure, and software-capability records;
- defines a non-circular exhaustive custody equation for payload, manifest,
  checksum, and detached final review receipt, with one global POSIX UTF-8
  bytewise locator order and a separate owner-controlled Git release decision;
- separates author-only identity writes from a byte-preserving reviewer path,
  labels only exact receipt binding as checked, and exercises it with positive
  and hostile tests;
- strengthens validation, cross-record reference checks, path-leak detection,
  semantic profile-trigger enforcement, version coherence, and hostile tests;
- retains public case studies only as historically pinned illustrations,
  acknowledges their later `v1.0.0` and `v1.0.1` GitHub Release objects without
  substituting them for the evidence pins, and grants no validation credit;
- uses `claim-disciplined` and removes the previous undefined guarantee-like
  wording.

No migration, adoption, review verdict, owner decision, tag, publication, or
release event is implied by this payload entry. Such events are recorded
separately against an exact Git identity.

## v0.1.1-public-draft — 2026-08-03

Published maintenance baseline and predecessor of v0.2.0.
