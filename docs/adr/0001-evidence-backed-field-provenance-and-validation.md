# [ADR-0001] Evidence-Backed Field Provenance & Strict Schema Validation

- Status: **Accepted**

## Context & Problem Statement

Enterprise document extraction pipelines process multi-page financial and operational documents (receipts, invoices, purchase orders, packing slips) across heterogeneous extractors (native PDF parsers, OCR engines, and VLMs).

Returning flat key-value JSON without source grounding makes it impossible to verify hallucinations, render bounding-box highlights in a Human-in-the-Loop (HITL) review UI, or pinpoint which extraction tier caused a regression. Additionally, floating-point rounding drift and silent schema mutations during multi-stage validation create subtle bugs in financial math checks.

## Decision Drivers

- Every extracted value must link back to a verbatim text snippet, 1-indexed page number, and resolution-independent bounding box so reviewers can verify fields against the source document.

- Relying on LLMs to self-report confidence scores wastes output tokens and produces poorly calibrated estimates.

- Monetary calculations across line items, taxes, and totals must not suffer from binary floating-point rounding errors.

## Considered Options

1. Flat Key-Value Schemas with Document-Level Metadata
2. Provenance-Wrapped Generic Fields (`ExtractedField[T]`) with strict invariants & objective confidence
3. Separate Sidecar Provenance Tables Linked by JSONPath

## Decision Outcome

*Chosen Option*: Provenance-Wrapped Generic Fields (`ExtractedField[T]`) with strict invariants & objective confidence, implemented in `src/docs_extractor/schemas/common.py`, because it co-locates normalized values, spatial evidence, and multi-tier lineage in a single validated contract across all document types.

## Verification

Verified via unit tests in `tests/unit/test_common_schemas.py`.