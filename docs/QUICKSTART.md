# Quickstart — VeriClaim Sentinel

Run from the repository root. Python 3.11 recommended; the final WSL regression suite also passed with Python 3.9.25.

```bash
python -m pip install -r requirements.txt
python -m pytest tests/ -v
python -m evaluation.run
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 (API documentation: http://127.0.0.1:8000/docs).

## Demonstration

1. Select CLM-SYN-001 and analyze. Inspect the coverage decision, EUR 1,550 compensation, evidence graph and downloadable PDF justification.
2. Select CLM-SYN-003 for contradiction detection and fraud review; explore the what-if laboratory.
3. Select CLM-SYN-002 and 004 to demonstrate missing evidence and exclusion handling.
4. Use the custom claim form with approved demonstration documents and photographs. Local audit history and JSON export are available.
5. For live raster damage segmentation, follow the [vision guide](VISION.md) to install the compatible runtime and place trained weights at models/damage.pt.

The core claim engine needs no external AI API. OCR for scanned documents and broader semantic contract retrieval are future development opportunities.

[Final evaluation](../results/final_wsl_evaluation.json) · [Regression results](../results/final_regression_tests.json)
