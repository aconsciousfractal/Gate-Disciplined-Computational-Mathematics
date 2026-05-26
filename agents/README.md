# Agent Protocols

This public skeleton describes agent packages as protocols only.

An implementation must provide:

- role;
- non-goals;
- input schema;
- output schema;
- runbook;
- gates;
- prompt contract;
- examples;
- tests;
- handoff contract.

Agents may propose artifacts and handoffs. They may not approve claims, widen
public language, or execute heavy/external workflows without a gate.
