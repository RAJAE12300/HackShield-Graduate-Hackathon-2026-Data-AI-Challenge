# VeriClaim Sentinel — Dream team
**Trust every decision. Trace every claim.**

Evidence-first insurance claim triage prototype for HackShield Graduate Hackathon 2026. The system combines structured claim forms, repair documents, policy clauses and optional vehicle-damage segmentation. It routes claims to automatic handling, human review or fraud review; a risk signal is not an accusation.

## Quick start (Python 3.11)
```bash
python -m pip install -r requirements.txt
python -m pytest -v
python -m evaluation.run
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000 and select an official synthetic case. API documentation: http://127.0.0.1:8000/docs. No paid API or secret is required. Use synthetic data only.

## Architecture
Form / PDF or TXT / optional raster image -> specialist extraction -> JSON Schema EvidenceStore -> deterministic arbiter -> independent invariant and citation verifier -> decision, evidence graph and next actions.
The arbiter receives the store only; no raw attachment access. Contract rules are implemented explicitly against the supplied synthetic contract (not a general semantic contract search engine). SHA-256 identifies identical attachments within a claim. Missing or contradictory inputs trigger review. Risk weights are heuristic, not calibrated probabilities.

## Measured baseline
Four official development cases, Windows, recorded in results/baseline_windows_2026-12-10.json:
| Case | Decision | Route | Risk |
|---|---|---|---|
| 001 | covered (EUR 1550) | automatic | 0 |
| 002 | undetermined | human_review | 0 |
| 003 | undetermined | fraud_review | 0.90 |
| 004 | not_covered | automatic | 0 |

Decision and routing accuracy 4/4, required clauses 4/4, verification passed 4/4, review rate 50%, mean latency 42.03 ms. These are development cases, not an independent test. A zero risk score means no scored contradiction was detected, not proof of legitimacy. Current confidence is null because no calibrated decision probability exists.

## Optional vision
See [docs/VISION.md](docs/VISION.md). YOLO11n-seg, seven classes, 1498 usable training images, 300 validation images, five epochs, RTX 4050. Measured pilot box mAP50 19.22%, mask mAP50 14.91%, mask mAP50–95 6.99%. See [pilot metrics](results/vision_pilot_2026-12-10.json). Validation was used for model selection; low recall makes vision advisory only. The official SVG fixtures are not raster photographs. Without local weights, the pipeline remains usable. Weights and source images are not distributed in this branch. The organizer lists VehiDE as Apache 2.0; independent dataset-license confirmation and Ultralytics redistribution review remain outstanding.

## Costs, limitations and safety
No metered external inference calls; local compute, electricity and hardware costs are excluded rather than estimated without measurements. Text extraction supports the supplied repair-estimate format, not arbitrary OCR or contracts. No production fraud or coverage validation, authentication, or calibrated uncertainty. Graph and next actions are derived from evidence, not external facts. No real customer data should be used. The measured latency excludes vision training and raster inference.
 
## Demo (5–8 minutes)
1. Show 001: evidence, clauses C-01/C-05 and deductible.
2. Show 002: missing estimate and human review.
3. Show 003: amount/date contradictions and fraud review without accusation.
4. Show 004: exclusion C-02.
5. Explain verifier, measured results, limitations and optional segmentation.

Organizer instructions: [BRIEF](BRIEF.md), [SUBMISSION](SUBMISSION.md), [RESULTS_EXPECTATIONS](RESULTS_EXPECTATIONS.md), [EVALUATION](EVALUATION.md).

## Updated prototype workspace
Custom synthetic claim upload, local SQLite audit history, clickable graph, JSON export and hypothetical reconciliation of contradictions. These new features require final runtime verification. Optional photo overlay uses local vision detections. Perceptual hash is recorded as advisory evidence, not proof of manipulation. Improved 5+20 epoch vision metrics: box mAP50 28.63%, mask mAP50 25.07%, mask recall 27.30%; see results/vision_improved_2026-12-10.json. Same validation subset, not independent testing.

### Standalone photo laboratory
Use the Vision laboratory at the top of the dashboard to upload a JPG/PNG and see live local model predictions, masks, bounding boxes and fingerprints. No claim required. Model weights must be placed locally in models/damage.pt. Photo analysis is advisory and does not authorize payment.

### Downloadable claim justification
After analyzing an official or custom claim, click **Download justification report (PDF)** in Decision overview. The report is built from the server-owned analysis snapshot, not browser-edited decision fields. It includes coverage, payment reasoning, fraud findings, policy citations, evidence sources, image observations and limitations. Snapshots are held in memory (last 32 analyses); reanalyze after a server restart. No extra dependencies beyond PyMuPDF.
