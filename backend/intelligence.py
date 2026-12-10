"""Explainability views derived from validated evidence, never fabricated facts."""
from backend.core import validate_store

def evidence_graph(output):
    store=output["evidence_store"]
    validate_store(store)
    result=output["decision"]
    nodes=[{"id":"claim","label":store["claim_id"],"kind":"claim"},
           {"id":"decision","label":result["route"],"kind":"decision"}]
    edges=[]
    for e in store["evidences"]:
        nodes.append({"id":e["evidence_id"],"label":e["evidence_id"],"kind":e["source_type"],"detail":e["claim"],"source":e.get("source_ref")})
        edges.append({"source":"claim","target":e["evidence_id"],"relation":"contains"})
    ids={n["id"] for n in nodes}
    for i,f in enumerate(store.get("findings",[])):
        fid=f"finding-{i}"
        nodes.append({"id":fid,"label":f["code"],"kind":"finding","detail":f["message"]})
        for ref in f["evidence_ids"]:
            if ref in ids: edges.append({"source":ref,"target":fid,"relation":"supports"})
        edges.append({"source":fid,"target":"decision","relation":"influences"})
    for ref in result.get("citations",[]):
        if ref in ids: edges.append({"source":ref,"target":"decision","relation":"cited_by"})
    return {"nodes":nodes,"edges":edges}

def next_actions(output):
    actions={"missing_estimate":"Request an authentic repair estimate.",
             "amount_conflict":"Reconcile the declared amount with the original repair estimate.",
             "date_conflict":"Verify incident and estimate dates with original records.",
             "missing_policy":"Retrieve the applicable policy and effective dates.",
             "invalid_policy":"Verify policy terms and deductible.",
             "invalid_form":"Request corrected and complete claim information.",
             "invalid_input":"Request a readable, supported attachment.",
             "extraction_failed":"Obtain a legible document or manually verify the amount.",
             "duplicate_attachment":"Confirm whether repeated evidence is intentional.",
             "estimate_conflict":"Identify the valid repair estimate."}
    return [{"trigger":f["code"],"action":actions.get(f["code"],"Verify evidence manually."),
             "evidence_ids":f["evidence_ids"],
             "conditional_outcome":"Reassess after independent verification; coverage is not guaranteed."}
             for f in output["evidence_store"].get("findings",[])]

def enrich(output):
    return {**output,"graph":evidence_graph(output),"next_actions":next_actions(output)}
