"""Evidence-first baseline. No claim-ID-specific decisions."""
import hashlib
import json
import re
from pathlib import Path
from datetime import date
from decimal import Decimal, InvalidOperation
from jsonschema import validate

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/synthetic-dataset"
SCHEMA = json.loads((ROOT / "contracts/evidence-store.schema.json").read_text())

def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))

def money(value):
    try:
        x = Decimal(str(value))
        return float(x) if x.is_finite() and 0 <= x <= 1e9 else None
    except (InvalidOperation, ValueError, TypeError):
        return None

def parse_date(value):
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return None

def validate_store(store):
    validate(store, SCHEMA)
    ids = [e["evidence_id"] for e in store["evidences"]]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate evidence ID")

def extract(claim, policies, base=DATA, allowed_root=ROOT/"data"):
    store = {"claim_id": str(claim.get("claim_id") or "unknown"), "domain":"auto",
             "evidences":[], "fraud":{"score":0,"signals":[]},
             "consistency":{"status":"consistent","issues":[]}, "findings":[]}
    def add(key, source, ref, value):
        eid = "ev-"+key
        store["evidences"].append({"evidence_id":eid,"source_type":source,"source_ref":ref,
            "claim":f"{key}: {value}","confidence":1.0,"attributes":{"value":value}})
        return eid
    def flag(code, message, refs, weight=0):
        store["findings"].append({"code":code,"message":message,"evidence_ids":refs,"weight":weight})
    incident = claim.get("incident") or {}
    if not isinstance(incident, dict): incident = {}
    typ = incident.get("type")
    description = incident.get("description")
    when = parse_date(incident.get("date"))
    declared = money(claim.get("estimated_amount_eur", incident.get("estimated_amount_eur")))
    add("incident-type","form","claim.json#/incident/type",typ)
    add("incident-date","form","claim.json#/incident/date",incident.get("date"))
    add("description","form","claim.json#/incident/description",description)
    add("declared-amount","form","claim.json#/estimated_amount_eur",declared)
    embedded=claim.get("policy")
    pid = claim.get("policy_id") or (embedded.get("policy_id") if isinstance(embedded,dict) else None)
    policy = next((p for p in policies if p.get("policy_id")==pid),None)
    add("policy","contract","policies.json#"+str(pid),policy)
    contract = (DATA/"contracts/auto-policy-synthetic.md").read_text(encoding="utf-8")
    for m in re.finditer(r"^## Clause (C-\d+) - ([^\n]+)\n\n(.*?)(?=\n## |\Z)",contract,re.M|re.S):
        add("clause-"+m[1].lower(),"contract","auto-policy-synthetic.md#"+m[1],m[3].strip())
    if not claim.get("claim_id") or not when or not isinstance(description,str) or not description.strip() or typ not in ("collision","mechanical_failure") or declared is None:
        flag("invalid_form","Required form fields missing or invalid",["ev-incident-date","ev-incident-type","ev-description","ev-declared-amount"])
    if not policy:
        flag("missing_policy","Policy not found",["ev-policy"])
    elif not parse_date(policy.get("effective_from")) or not parse_date(policy.get("effective_to")) or money(policy.get("deductible_eur")) is None or not isinstance(policy.get("coverage"),list):
        flag("invalid_policy","Policy data incomplete",["ev-policy"])
    attachments = claim.get("attachments",[])
    if not isinstance(attachments,list):
        attachments=[]
        flag("invalid_attachments","Invalid attachment list",[])
    amounts=[]
    hashes={}
    for i,item in enumerate(attachments[:30]):
        name = item.get("path") if isinstance(item,dict) else item
        key=str(i)
        ref=add("attachment-"+key,"form","claim.json#/attachments/"+key,name)
        try:
            if not isinstance(name,str): raise ValueError("invalid path")
            path=(base/name).resolve()
            if not path.is_relative_to(allowed_root.resolve()): raise ValueError("unsafe path")
            if path.stat().st_size>10_000_000: raise ValueError("file too large")
            raw=path.read_bytes()
            digest=hashlib.sha256(raw).hexdigest()
            ext=path.suffix.lower()
            kind="image" if ext in (".svg",".jpg",".jpeg",".png") else "pdf"
            hashid=add("hash-"+key,kind,name,digest)
            if digest in hashes:
                flag("duplicate_attachment","Duplicate within claim; verify reuse",[hashes[digest],hashid])
            hashes[digest]=hashid
            if ext in (".svg",".jpg",".jpeg",".png"):
                # Integrity evidence only: no unsupported damage predictions.
                if ext==".svg":
                    if b"<svg" not in raw[:4096]: raise ValueError("invalid SVG")
                else:
                    from PIL import Image
                    from io import BytesIO
                    with Image.open(BytesIO(raw)) as im:
                        if im.width*im.height>25_000_000: raise ValueError("image too large")
                        im.verify()
                    with Image.open(BytesIO(raw)) as im:
                        gray=im.convert("L").resize((9,8))
                        px=list(gray.getdata())
                        dh=sum(int(px[y*9+x]>px[y*9+x+1])<<(y*8+x) for y in range(8) for x in range(8))
                        add("perceptual-hash-"+key,"image",name,format(dh,"016x"))
                        add("image-dimensions-"+key,"image",name,{"width":im.width,"height":im.height})
                if ext==".svg":
                    add("image-status-"+key,"image",name,"Synthetic SVG; raster model not applicable")
                else:
                    from vision.inference import predict_damage
                    visual=predict_damage(path)
                    add("image-status-"+key,"image",name,visual["status"])
                    for n,detection in enumerate(visual["detections"]):
                        eid=add("damage-"+key+"-"+str(n),"image",name,detection)
                        store["evidences"][-1]["confidence"]=detection["confidence"]
                    # Vision observations are advisory until validated for coverage use.
                continue
            if ext==".txt":
                text=raw.decode("utf-8")
            elif ext==".pdf":
                import pymupdf
                with pymupdf.open(stream=raw,filetype="pdf") as pdf:
                    if len(pdf)>30: raise ValueError("too many pages")
                    text="\n".join(p.get_text() for p in pdf)
            else:
                raise ValueError("unsupported format")
            m=re.search(r"Montant total TTC:\s*(\d+(?:[.,]\d+)?)\s*EUR",text,re.I)
            if m and money(m[1].replace(",",".")) is not None:
                amount=money(m[1].replace(",","."))
                eid=add("repair-amount-"+key,"pdf",name+"#Montant total TTC",amount)
                amounts.append((amount,eid))
                if typ=="collision" and declared and abs(amount-declared)/declared>.20:
                    flag("amount_conflict","Declared amount differs by more than 20% from estimate",["ev-declared-amount",eid],.45)
            else:
                flag("extraction_failed","Repair amount unavailable",[ref])
            m=re.search(r"Date du devis:\s*(\d{4}-\d{2}-\d{2})",text)
            if m:
                dt=parse_date(m[1])
                eid=add("repair-date-"+key,"pdf",name+"#Date du devis",m[1])
                if not dt: flag("invalid_date","Invalid repair date",[eid])
                elif typ=="collision" and when and dt<when:
                    flag("date_conflict","Repair estimate predates incident",["ev-incident-date",eid],.45)
        except Exception as exc:
            flag("invalid_input","Attachment unavailable or invalid: "+type(exc).__name__,[ref])
    if typ=="collision" and not amounts:
        flag("missing_estimate","Repair estimate required",["ev-incident-type"])
    if len(set(a for a,e in amounts))>1:
        flag("estimate_conflict","Multiple conflicting repair estimates",[e for a,e in amounts],.45)
    flags=store["findings"]
    risk=min(1,sum(max(f["weight"] for f in flags if f["code"]==c) for c in {f["code"] for f in flags}))
    store["fraud"]={"score":risk,"signals":[f["message"] for f in flags if f["weight"]]}
    store["consistency"]={"status":"inconsistent" if risk else "ambiguous" if flags else "consistent","issues":[f["message"] for f in flags]}
    validate_store(store)
    return store

def arbitrate(store):
    """No raw file access. Accepts only evidence records."""
    validate_store(store)
    facts={e["evidence_id"]:e["attributes"]["value"] for e in store["evidences"]}
    typ=facts.get("ev-incident-type")
    policy=facts.get("ev-policy")
    when=parse_date(facts.get("ev-incident-date"))
    amounts=[(k,v) for k,v in facts.items() if k.startswith("ev-repair-amount-")]
    decision,route,clauses,amount="undetermined","human_review",["C-03"],None
    reason="Evidence incomplete or ambiguous."
    if store["fraud"]["score"]>=.45:
        route,clauses,reason="fraud_review",["C-01","C-04"],"Material contradictions require specialist verification; not proof of fraud."
    elif store["consistency"]["status"]=="consistent" and policy:
        start,end=parse_date(policy.get("effective_from")),parse_date(policy.get("effective_to"))
        if typ=="mechanical_failure":
            decision,route,clauses,reason="not_covered","automatic",["C-02"],"Mechanical failure without an insured collision is excluded."
        elif typ=="collision" and when and start and end and start<=when<=end and "collision_damage" in policy["coverage"] and amounts:
            decision,route,clauses,reason="covered","automatic",["C-01","C-05"],"Documented collision within policy dates; deductible applied."
            amount=max(0,amounts[0][1]-money(policy["deductible_eur"]))
    refs=["ev-incident-type","ev-policy","ev-incident-date","ev-description","ev-declared-amount"]
    refs += [k for k in facts if k.startswith("ev-repair-")]
    refs += ["ev-clause-"+c.lower() for c in clauses]
    refs += [e for f in store.get("findings",[]) for e in f["evidence_ids"]]
    return {"claim_id":store["claim_id"],"decision":decision,"route":route,
        "fraud_score":store["fraud"]["score"],"fraud_signals":store["fraud"]["signals"],
        "eligible_amount_eur":amount,"citations":list(dict.fromkeys(refs)),"clauses":clauses,
        "confidence":None,"needs_human_review":route!="automatic","explanation":reason}

def verify(store, result):
    validate_store(store)
    ids={e["evidence_id"] for e in store["evidences"]}
    errors=[]
    if not result.get("citations") or not set(result["citations"])<=ids:
        errors.append("citation_invalid")
    if not all("ev-clause-"+c.lower() in result.get("citations",[]) for c in result.get("clauses",[])):
        errors.append("clause_citation_missing")
    if result.get("route")=="automatic" and store["consistency"]["status"]!="consistent":
        errors.append("unsafe_automatic_decision")
    # Recompute critical invariants independently of the proposed explanation.
    facts={e["evidence_id"]:e["attributes"]["value"] for e in store["evidences"]}
    if result.get("decision")=="covered":
        p=facts.get("ev-policy") or {}
        amounts=[v for k,v in facts.items() if k.startswith("ev-repair-amount-")]
        d=parse_date(facts.get("ev-incident-date"))
        start,end=parse_date(p.get("effective_from")),parse_date(p.get("effective_to"))
        deductible=money(p.get("deductible_eur"))
        if not (facts.get("ev-incident-type")=="collision" and d and start and end and start<=d<=end and "collision_damage" in p.get("coverage",[]) and amounts and deductible is not None and result.get("eligible_amount_eur")==max(0,amounts[0]-deductible)):
            errors.append("coverage_invariant_failed")
    if result.get("decision")=="not_covered" and facts.get("ev-incident-type")!="mechanical_failure":
        errors.append("exclusion_invariant_failed")
    return errors

def run(claim, policies, base=DATA, allowed_root=ROOT/"data"):
    store=extract(claim,policies,base,allowed_root)
    result=arbitrate(store)
    errors=verify(store,result)
    if errors:
        result={"claim_id":store["claim_id"],"decision":"undetermined","route":"human_review",
                "fraud_score":store["fraud"]["score"],"fraud_signals":store["fraud"]["signals"],
                "citations":[],"clauses":[],"eligible_amount_eur":None,"confidence":None,
                "needs_human_review":True,"explanation":"Proposed decision withheld by verifier."}
    return {"evidence_store":store,"decision":result,"verification":{"passed":not errors,"errors":errors}}
