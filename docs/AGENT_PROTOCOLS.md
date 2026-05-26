# Agent Protocols

PAPP agents are protocols before they are agents.

They produce structured artifacts, not authority. They may propose updates,
red-team findings, and handoffs, but cannot approve claim promotion, publish
public language, or execute heavy routes without a gate.

Standard package:

```text
agents/<agent_name>/
+-- AGENT.md
+-- ROLE.md
+-- NON_GOALS.md
+-- INPUT_SCHEMA.json
+-- OUTPUT_SCHEMA.json
+-- RUNBOOK.md
+-- GATES.md
+-- PROMPT_CONTRACT.md
+-- EXAMPLES/
+-- TESTS/
+-- HANDOFF.md
```

First protocolized agents:

- Red Team Agent
- Claim Curator Agent
- Source Lock Agent
- Reviewer Kit Agent
- Experiment Ledger Agent

Hard rules:

- agents cannot approve claim promotion;
- agents must list source files read;
- agents must separate facts from inferences;
- agents must report uncertainty and blocked items;
- agents must not silently widen public claims.
