import pymupdf
from backend.core import load,run
from backend.intelligence import enrich
from backend.report import build_pdf,remember,lookup

def test_claim_report():
    output=enrich(run(load("claims.json")[0],load("policies.json")))
    snapshot=remember(output)
    pdf=build_pdf(lookup(snapshot["report_id"]))
    with pymupdf.open(stream=pdf,filetype="pdf") as doc:
        text=" ".join(p.get_text() for p in doc)
        assert "CLM-SYN-001" in text
        assert "1,550.00" in text
        assert "ev-clause-c-05" in text
        assert "PASSED" in text
