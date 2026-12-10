# VeriClaim Sentinel
### Trust every decision. Trace every claim.

**Dream team · HackShield Graduate Hackathon 2026 · Data & AI Challenge**

> An intelligent insurance claims assistant that transforms fragmented evidence into explainable, traceable and actionable decisions.

VeriClaim Sentinel brings vehicle damage recognition, document intelligence, policy reasoning, fraud investigation and decision verification together in one integrated workspace. Designed around the needs of insurance claims specialists, it connects every recommendation to its supporting evidence and produces a professional justification report ready for review.

## The opportunity

| Insurance challenge | Sentinel capability | Intended business impact |
|---|---|---|
| Manual inspection of vehicle photographs | AI damage detection and segmentation | Accelerate initial damage assessment |
| Fragmented claim forms and repair documents | Structured multimodal extraction | Reduce manual reconciliation |
| Complex policy conditions | Contractual reasoning and clause citations | Improve consistency of decisions |
| Contradictory declarations | Explainable fraud risk indicators | Prioritize investigations |
| Incomplete claims | Intelligent review routing | Direct specialist attention where needed |
| Difficult-to-audit decisions | Evidence graph and independent verification | Strengthen traceability |
| Manual preparation of justification documents | Automatic PDF decision report | Streamline claims administration |

These are intended business outcomes to validate during an insurer pilot.

## Explore the application

- **Vehicle Damage Laboratory:** upload a photograph, inspect predicted damage classes, compare original and segmented images, and examine forensic fingerprints.
- **Claim Investigation Workspace:** analyze supplied cases or submit a new claim with a form, repair documents and photographs.
- **Fraud Intelligence:** identify amount inconsistencies, contradictory dates, missing evidence and repeated attachments.
- **Decision Intelligence:** determine coverage, calculate eligible compensation, identify applicable clauses and route cases for specialist review when necessary.
- **Evidence Knowledge Graph:** explore the relationships linking claims, extracted facts, findings and decisions.
- **Counterfactual Laboratory:** explore how hypothetical reconciliation of conflicting evidence changes an official case's assessment, without changing the original evidence.
- **Audit and Reporting:** consult local analysis history, export structured JSON and download a concise, branded PDF claim justification.

## Architecture

```mermaid
flowchart TD
    A[Claim intake] --> B[Form specialist]
    A --> C[Document specialist]
    A --> D[Vision and forensic specialist]
    P[Policy and contract] --> E[Validated EvidenceStore]
    B --> E
    C --> E
    D --> E
    E --> F[Fraud and consistency assessment]
    F --> G[Evidence-only decision arbiter]
    G --> H[Independent decision verifier]
    H --> I[Decision and routing]
    H --> J[Evidence knowledge graph]
    H --> K[PDF justification and audit]
    E --> L[Counterfactual laboratory]
```

The deterministic orchestration layer combines structured evidence with probabilistic computer vision observations. The arbiter uses only the validated EvidenceStore; it does not access raw attachments. A separate verifier checks citations, financial calculations and critical decision invariants before release. Contractual reasoning uses explicit rules derived from the supplied policy clauses.

| Layer | Technology |
|---|---|
| Interface | Responsive HTML, CSS, JavaScript and SVG |
| API and orchestration | Python, FastAPI, Uvicorn |
| AI vision | PyTorch, YOLO11n-seg, Ultralytics |
| Document processing | PyMuPDF, structured extraction |
| Evidence contract | JSON Schema |
| Image forensics | SHA-256, perceptual hashing |
| Audit storage | SQLite |
| Reporting | PyMuPDF PDF generation |
| Validation | pytest, reproducible evaluation scripts |

## AI vehicle damage intelligence

Our final model uses transfer learning with **5 initial epochs followed by 20 additional epochs**, trained on an NVIDIA RTX 4050 Laptop GPU. The dataset preparation pipeline converts VehiDE polygon annotations into segmentation labels.

| Training configuration | Value |
|---|---|
| Architecture | YOLO11n-seg |
| Damage categories | 7 |
| Usable training images | 1,498 |
| Validation images | 300 |
| Validation damage instances | 779 |
| Input resolution | 640 × 640 |
| Final training batch | 8 |
| Total training epochs | 25 |

The seven classes cover broken lights, missing parts, dents, tears, punctures, paint scratches and broken glass.

### Measured model improvement

| Metric | Initial 5 epochs | Final 5 + 20 epochs |
|---|---:|---:|
| Detection precision | 31.43% | **38.23%** |
| Detection recall | 20.25% | **29.50%** |
| Detection mAP50 | 19.22% | **28.63%** |
| Detection mAP50–95 | 9.26% | **16.27%** |
| Segmentation precision | 28.27% | **34.39%** |
| Segmentation recall | 16.28% | **27.30%** |
| Segmentation mAP50 | 14.91% | **25.07%** |
| Segmentation mAP50–95 | 6.99% | **12.76%** |

**+68.2% relative segmentation mAP50 improvement** following additional training. Final reported GPU inference was 8.1 ms per image in the validation benchmark, excluding preprocessing, postprocessing and application overhead. Live standalone photo analysis and segmentation overlays were demonstrated locally.

[Final evaluation data](results/vision_improved_2026-12-10.json) · [Initial benchmark](results/vision_pilot_2026-12-10.json) · [Training guide](docs/VISION.md)

The validation subset was also used for model selection. Visual observations support specialist assessment; independent validation and higher recall are priorities for operational deployment.

## Evidence-driven claim intelligence

The following results were measured on the four official development cases:

| Case | Coverage | Routing | Risk indicator |
|---|---|---|---:|
| CLM-SYN-001 | Covered — EUR 1,550 | Automatic | 0/100 |
| CLM-SYN-002 | Undetermined | Human review | 0/100 |
| CLM-SYN-003 | Undetermined | Fraud review | 90/100 |
| CLM-SYN-004 | Not covered | Automatic | 0/100 |

| Baseline evaluation | Result |
|---|---:|
| Correct coverage decisions | 4/4 |
| Correct routing | 4/4 |
| Required contractual citations | 4/4 |
| Verification passed | 4/4 |
| Review routing rate | 50% |
| Mean baseline analysis latency (Windows) | 42.03 ms |
| Final analysis latency (WSL) | **17.84 ms** |

[Final WSL results](results/final_wsl_evaluation.json) · [Recorded baseline results](results/baseline_windows_2026-12-10.json)

The final WSL run reproduced all four correct decisions, routes, required clauses and verification checks. Observed latency was 57.6% lower than the initial Windows run; different execution environments prevent attribution to code optimization alone.

These are development-set measurements, not estimates of production accuracy. The latency is for the baseline claim engine without raster inference. Fraud indicators are explainable heuristic scores, not probabilities or confirmed fraud.

### From evidence to compensation

For CLM-SYN-001, Sentinel connects the repair estimate and policy conditions to a clear financial decision:

| Financial assessment | Amount |
|---|---:|
| Repair estimate | EUR 1,850 |
| Policy deductible | − EUR 300 |
| **Eligible compensation** | **EUR 1,550** |

The decision cites C-01 (collision coverage) and C-05 (deductible application), passes verification and can be exported as a branded PDF justification. The evidence references remain available for review.

## Enterprise deployment and economic potential

Illustrative operating scenario: **10,000 claims/month**, three photographs and five document pages per claim.

| Infrastructure | Indicative monthly budget (EUR) |
|---|---:|
| Application and API hosting | 150–400 |
| GPU inference infrastructure | 300–900 |
| OCR and document processing | 100–500 |
| Managed database and audit storage | 100–300 |
| Encrypted storage and backups | 50–200 |
| Monitoring, security and networking | 150–500 |
| **Total infrastructure** | **850–2,800** |

Estimated infrastructure cost: **EUR 0.085–0.28 per claim** at the assumed volume. A scoped enterprise pilot may require EUR 40,000–100,000 in initial implementation and EUR 5,000–15,000/month in technical staffing. These are planning allowances, not vendor quotes or AXA expenditure; actual costs depend on procurement, traffic, security, retention and integration requirements.

For illustration, saving ten minutes on each of 10,000 claims releases approximately 1,667 staff hours per month. At an assumed EUR 25/hour, that represents EUR 41,667/month of potential productivity capacity, subject to pilot measurement and actual redeployment. The current local application requires no metered external inference API.

### Growth roadmap

| Development opportunity | Next milestone |
|---|---|
| Vision intelligence | Expand training coverage and independently validate recall and calibration |
| Document and policy intelligence | Support diverse scanned invoices through OCR and broader contract retrieval |
| Enterprise integration | Connect approved insurer policy, claim and workflow systems |
| Responsible operational AI | Validate outcomes with claims specialists and introduce feedback loops |
| Secure scale | Authentication, role-based access, encryption, monitoring and retention governance |

## Submission documents

[Final technical and business report](Dream_team_VeriClaim_Sentinel_Submission.pdf) · [Example claim decision](results/example-decision.json) · [Quickstart](docs/QUICKSTART.md) · [Vision reproduction guide](docs/VISION.md)

The example decision illustrates the observed CLM-SYN-001 output; regenerate it using the API or the application JSON export. Confidence is null because no calibrated decision probability is available.

## Quick start

Python 3.11 recommended for the core application. The vision model was trained in WSL with Python 3.9, PyTorch 2.5.1+cu121 and Ultralytics 8.4.233.

```bash
git clone --branch BRANCH_Dream-team --single-branch https://github.com/RAJAE12300/HackShield-Graduate-Hackathon-2026-Data-AI-Challenge.git
cd HackShield-Graduate-Hackathon-2026-Data-AI-Challenge
python -m pip install -r requirements.txt
python -m pytest tests/ -v
python -m evaluation.run
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. Interactive API documentation is available at **/docs**.

To activate the vision laboratory, install a compatible PyTorch distribution and the dependencies in requirements-vision.txt, then place the trained checkpoint at models/damage.pt. The [training guide](docs/VISION.md) provides reproduction steps. Source images and checkpoints are not bundled in this branch; the claim engine can run independently. Use approved demonstration data only. The organizer lists VehiDE as Apache 2.0; verify dataset and model licensing before redistribution or enterprise deployment.

## Demonstration journey

1. Upload a vehicle photograph and inspect the AI segmentation.
2. Analyze CLM-SYN-001 and download the insurance claim justification PDF.
3. Analyze CLM-SYN-003, inspect the fraud findings and explore the evidence graph and what-if laboratory.
4. Demonstrate missing-document review (002) and the mechanical-failure exclusion (004).
5. Present the measured improvement, operational potential and deployment roadmap.

## Repository guide

| Path | Purpose |
|---|---|
| backend/ | Evidence extraction, arbitration, verification, reporting and API |
| frontend/ | Integrated investigation workspace |
| vision/ | Dataset preparation, training and inference |
| contracts/ | Organizer EvidenceStore schema |
| evaluation/ | Repeatable evaluation |
| tests/ | Automated regression tests |
| results/ | Recorded measurements |
| docs/ | Architecture and reproduction notes |

Organizer references: [Brief](BRIEF.md) · [Evaluation](EVALUATION.md) · [Submission](SUBMISSION.md) · [Expected results](RESULTS_EXPECTATIONS.md).

## Dream team

**Rajae Fdili** · [GitHub](https://github.com/RAJAE12300)  
**Khadija Nachid Idrissi** · [GitHub](https://github.com/Khadija123-git)

**VeriClaim Sentinel — Intelligent claims. Transparent decisions. Stronger trust.**

## Final regression verification

**8/8 automated tests passed in 1.05 seconds** in the final WSL regression run. Tests cover official claim cases, missing documents, fabricated citations, incorrect compensation, the photo adapter, PDF generation and counterfactual evidence preservation. Five dependency deprecation warnings were reported; no test failed.

[Recorded regression test results](results/final_regression_tests.json)
