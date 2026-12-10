"""Generate a paginated PDF from a server-owned claim analysis snapshot."""
from collections import OrderedDict
from threading import Lock
from uuid import uuid4
from copy import deepcopy
from datetime import datetime,timezone
from html import escape
import io,json
import pymupdf

_cache=OrderedDict()
_lock=Lock()

def remember(output):
    token=uuid4().hex
    with _lock:
        _cache[token]=deepcopy(output)
        while len(_cache)>32:_cache.popitem(last=False)
    return {**output,"report_id":token}

def lookup(token):
    with _lock:return _cache.get(token)

def build_pdf(output):
    s=output["evidence_store"];d=output["decision"];v=output["verification"]
    facts={e["evidence_id"]:e["attributes"]["value"] for e in s["evidences"]}
    p=facts.get("ev-policy") or {}
    def safe(value):
        return escape(str(value if value is not None else "Pending review"))
    def money(value):
        return "EUR "+f"{value:,.2f}" if isinstance(value,(int,float)) else "Pending review"
    def pretty(value):
        return str(value).replace("_"," ").capitalize()
    def table(rows):
        return "<table>"+ "".join("<tr><th>"+safe(k)+"</th><td>"+safe(val)+"</td></tr>" for k,val in rows)+"</table>"
    amounts=[value for k,value in facts.items() if k.startswith("ev-repair-amount-")]
    status="PASSED" if v["passed"] else "WITHHELD"
    parts=["<h1>Insurance claim justification</h1><p class='sub'>AI-POWERED CLAIM INTELLIGENCE / DECISION RECORD</p>",
           "<h2>Claim overview</h2>",table([("Claim reference",d["claim_id"]),("Policy",p.get("policy_id")),("Incident date",facts.get("ev-incident-date")),("Incident",facts.get("ev-description"))]),
           "<h2>Decision &amp; financial assessment</h2>",table([("Coverage decision",pretty(d["decision"])),("Routing",pretty(d["route"])),("Repair estimate"," / ".join(money(a) for a in amounts) if amounts else "Not available"),("Policy deductible",money(p.get("deductible_eur"))),("Eligible compensation",money(d["eligible_amount_eur"]) if d["decision"]!="not_covered" else "Not eligible"),("Risk indicator",str(round(d["fraud_score"]*100))+"/100"),("Decision verification",status)]),
           "<p class='reason'>"+safe(d["explanation"])+"</p>","<h2>Contractual justification</h2>"]
    clause_names={"C-01":"Collision coverage","C-02":"Mechanical failure exclusion","C-03":"Required evidence","C-04":"Contradiction review","C-05":"Deductible application"}
    rows=[]
    for c in d["clauses"]:
        eid="ev-clause-"+c.lower()
        rows.append((c+" / "+clause_names.get(c,"Policy clause"),facts.get(eid,"See contract")))
    parts.append(table(rows) if rows else "<p>Contractual grounds require review.</p>")
    findings=s.get("findings",[])
    if findings:
        parts.append("<h2>Investigation findings</h2>")
        parts.append(table([(pretty(f["code"]),f["message"]) for f in findings]))
    actions=output.get("next_actions",[])
    if actions:
        parts.append("<h2>Recommended next steps</h2>")
        parts.append("<ul>"+"".join("<li>"+safe(a["action"])+"</li>" for a in actions)+"</ul>")
    labels={"be_den":"Broken light","mat_bo_phan":"Missing part","mop_lom":"Dent","rach":"Tear","thung":"Puncture","tray_son":"Paint scratch","vo_kinh":"Broken glass"}
    visual=[labels.get(val.get("label"),val.get("label")) for k,val in facts.items() if k.startswith("ev-damage-") and isinstance(val,dict)]
    if visual:parts.append("<h2>AI visual observations</h2><p>"+safe(", ".join(dict.fromkeys(str(z) for z in visual)))+"</p>")
    parts.append("<h2>Evidence references</h2><p class='refs'>"+safe(" | ".join(d["citations"]))+"</p>")
    css="body{font-family:sans-serif;font-size:9pt;color:#203247} h1{font-size:23pt;color:#102b40;margin:0 0 4pt} h2{font-size:12pt;color:#096b79;margin:12pt 0 5pt} p{margin:4pt 0} .sub{font-size:9pt;color:#096b79;letter-spacing:1px} table{width:100%;border-collapse:collapse} th,td{border:1px solid #d5e2e8;padding:5pt;text-align:left;vertical-align:top} th{width:34%;background:#edf5f6;color:#14394a} td{background:#ffffff} .reason{background:#edf5f6;padding:7pt} .refs{font-size:8pt;color:#486272}"
    story=pymupdf.Story(html="".join(parts),user_css=css)
    buf=io.BytesIO()
    writer=pymupdf.DocumentWriter(buf)
    page=pymupdf.paper_rect("a4")
    area=page+(42,77,-42,-43)
    more=True
    while more:
        device=writer.begin_page(page)
        more,_=story.place(area)
        story.draw(device)
        writer.end_page()
    writer.close()
    doc=pymupdf.open(stream=buf.getvalue(),filetype="pdf")
    for i,pg in enumerate(doc):
        pg.draw_rect(pymupdf.Rect(0,0,pg.rect.width,59),color=None,fill=(.063,.169,.251))
        pg.insert_text((42,26),"VERICLAIM SENTINEL",fontsize=17,fontname="hebo",color=(1,1,1))
        pg.insert_text((42,43),"Trust every decision. Trace every claim.",fontsize=9,color=(.65,.86,.88))
        pg.draw_line((42,pg.rect.height-32),(pg.rect.width-42,pg.rect.height-32),color=(.8,.87,.89))
        pg.insert_text((42,pg.rect.height-18),"Decision support record | "+datetime.now(timezone.utc).strftime("%Y-%m-%d"),fontsize=8,color=(.25,.36,.43))
        pg.insert_text((pg.rect.width-65,pg.rect.height-18),f"{i+1}/{len(doc)}",fontsize=8,color=(.25,.36,.43))
    data=doc.tobytes()
    doc.close()
    return data
