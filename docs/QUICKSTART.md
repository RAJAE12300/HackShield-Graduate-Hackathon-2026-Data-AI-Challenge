# Run the initial prototype
Python 3.11 or 3.12 recommended.
```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m evaluation.run
python -m uvicorn backend.main:app --reload
```
Open http://127.0.0.1:8000. Current UI is a dependency-free HTML prototype, not the final React UI. It supports the official four synthetic cases only. File uploads, OCR, raster damage inference, semantic retrieval and persistent review queue remain pending. No external model is required for this baseline. All data is synthetic.
