> Historical planning document; for the delivered implementation and measured results see the [final README](../README.md).

# VeriClaim Sentinel — Dream team

## Phase 0 design record
Use the organizer's JSON Schema unchanged. A deterministic orchestrator collects evidence from form, document and optional vision/forensic adapters. The blind arbiter accepts only validated evidence; every decision fact has evidence IDs. Verify proposed decision after arbitration before release. Preserve original files.

## Data
Official synthetic pack: four development cases, policy JSON and clauses. The sample demo has a different form shape and no explicit policy validity dates; normalize it without inventing dates. TXT serves as PDF-like evidence. SVG illustrations are not real damage photographs.
VehiDE: organizer reports 2.35 GB, 13,945 images, Apache-2.0 listed on Kaggle. License and actual model weights still require independent verification. Do not commit images or credentials. No pretrained damage model is assumed available.

## Implementation gates
1. Validated form and text/PDF extraction, contract clause retrieval, fraud signals and blind routing.
2. All four supplied cases plus separately authored perturbations; no claim-ID logic.
3. Evidence graph, independent post-decision verifier and actionable counterfactuals.
4. FastAPI and React dashboard; local operation without API key.
5. Optional raster vision adapter only with verified weights and measured results.
6. Reproducible evaluation, security tests, README and PDF report.

## Evaluation
Development examples are not independent test data. Freeze additional cases and labels before tuning. Report sample counts, routing/decision accuracy, review rate, citation validity, latency and limitations. Fraud risk is not a probability or proof. Missing evidence alone is not fraud.

## Status
Research of organizer files complete; external model/license verification pending. No measured results yet.
