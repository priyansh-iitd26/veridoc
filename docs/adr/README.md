# Architectural Decision Records (ADRs)

This directory contains Architectural Decision Records (ADRs) documenting the high-impact technical decisions, system constraints, and cost/latency trade-offs made during the design and development of this system.

## ADR Index

| ID | Title | Status | Key Trade-off / Summary |
| :--- | :--- | :--- | :--- |
| [ADR-0001](./0001-evidence-backed-field-provenance-and-validation.md) | Evidence-Backed Field Provenance & Strict Schema Validation | Accepted | Larger JSON payloads and per-tier coordinate normalization, in exchange for verifiable source grounding, HITL highlights, and exact `Decimal` math. |

## Status Definitions

* **Accepted:** Approved and actively implemented in the codebase.
* **Deprecated:** No longer relevant due to changed system requirements.
* **Superseded:** Replaced by a newer ADR (linked in the superseded record).