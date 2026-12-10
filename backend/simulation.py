"""Hypothetical corrections on copies of evidence; no original claim changes."""
from copy import deepcopy
from backend.core import arbitrate,verify,validate_store

def simulate(store):
    validate_store(store)
    s=deepcopy(store)
    facts={e["evidence_id"]:e for e in s["evidences"]}
    amounts=[e for k,e in facts.items() if k.startswith("ev-repair-amount-")]
    dates=[e for k,e in facts.items() if k.startswith("ev-repair-date-")]
    changes=[]
    resolved=set()
    def change(e,value):
        before=e["attributes"]["value"]
        e["attributes"]["value"]=value
        e["claim"]="HYPOTHETICAL ONLY: "+str(value)
        e["confidence"]=0
        changes.append({"evidence_id":e["evidence_id"],"before":before,"after":value})
    codes={f["code"] for f in s.get("findings",[])}
    if "amount_conflict" in codes and len(amounts)==1:
        change(facts["ev-declared-amount"],amounts[0]["attributes"]["value"])
        resolved.add("amount_conflict")
    if "date_conflict" in codes and dates:
        for e in dates:
            if e["attributes"]["value"]<facts["ev-incident-date"]["attributes"]["value"]:
                change(e,facts["ev-incident-date"]["attributes"]["value"])
        resolved.add("date_conflict")
    flags=[f for f in s.get("findings",[]) if f["code"] not in resolved]
    s["findings"]=flags
    risk=min(1,sum(max(f["weight"] for f in flags if f["code"]==c) for c in {f["code"] for f in flags}))
    s["fraud"]={"score":risk,"signals":[f["message"] for f in flags if f["weight"]]}
    s["consistency"]={"status":"inconsistent" if risk else "ambiguous" if flags else "consistent","issues":[f["message"] for f in flags]}
    d=arbitrate(s)
    errors=verify(s,d)
    return {"hypothetical":True,"changes":changes,"resolved_signals":sorted(resolved),"remaining_findings":flags,
            "decision":d if not errors else None,"verification_errors":errors,
            "warning":"Simulation only. Corrections must be independently authenticated; never alter original evidence."}
