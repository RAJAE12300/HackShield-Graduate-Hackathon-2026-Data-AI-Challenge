"""Run from repository root: python -m evaluation.run"""
import json
from pathlib import Path
from time import perf_counter
from backend.core import load,run

def main():
    expected={c["claim_id"]:c for c in load("expected-results.json")}
    rows=[]
    for claim in load("claims.json"):
        start=perf_counter()
        out=run(claim,load("policies.json"))
        d=out["decision"]
        target=expected[claim["claim_id"]]
        rows.append({"claim_id":claim["claim_id"],"decision":d["decision"],"route":d["route"],
          "expected_decision":target["coverage_decision"],"expected_route":target["route"],
          "decision_correct":d["decision"]==target["coverage_decision"],"route_correct":d["route"]==target["route"],
          "required_clauses_present":set(target["required_citations"])<=set(d["clauses"]),
          "verification_passed":out["verification"]["passed"],"risk_score":d["fraud_score"],"latency_ms":(perf_counter()-start)*1000})
    n=len(rows)
    results={"dataset":"official development cases; not independent validation","n":n,
       "decision_accuracy":sum(r["decision_correct"] for r in rows)/n,
       "routing_accuracy":sum(r["route_correct"] for r in rows)/n,
       "review_rate":sum(r["route"]!="automatic" for r in rows)/n,
       "mean_latency_ms":sum(r["latency_ms"] for r in rows)/n,"cases":rows}
    Path("results").mkdir(exist_ok=True)
    Path("results/development.json").write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))

if __name__=="__main__":main()
