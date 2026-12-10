from copy import deepcopy
from backend.core import load,run,verify

def test_official_cases():
    expected={x["claim_id"]:x for x in load("expected-results.json")}
    for claim in load("claims.json"):
        output=run(claim,load("policies.json"))
        actual=output["decision"]
        target=expected[claim["claim_id"]]
        assert actual["decision"]==target["coverage_decision"]
        assert actual["route"]==target["route"]
        assert set(target["required_citations"])<=set(actual["clauses"])
        assert output["verification"]["passed"]

def test_missing_document():
    claim=deepcopy(load("claims.json")[0])
    claim["attachments"]=[]
    assert run(claim,load("policies.json"))["decision"]["route"]=="human_review"

def test_citation_attack():
    output=run(load("claims.json")[0],load("policies.json"))
    output["decision"]["citations"].append("ev-invented")
    assert "citation_invalid" in verify(output["evidence_store"],output["decision"])

def test_wrong_amount():
    output=run(load("claims.json")[0],load("policies.json"))
    output["decision"]["eligible_amount_eur"]=999999
    assert "coverage_invariant_failed" in verify(output["evidence_store"],output["decision"])
