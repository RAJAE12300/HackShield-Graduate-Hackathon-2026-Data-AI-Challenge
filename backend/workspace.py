"""Bounded synthetic uploads and local audit records."""
import base64,binascii,json,sqlite3,uuid
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime,timezone
from backend.core import load,run
from backend.intelligence import enrich

ROOT=Path(__file__).resolve().parents[1]
def analyze_upload(payload):
    if not isinstance(payload,dict):raise ValueError("Expected object")
    claim=payload.get("claim")
    files=payload.get("files",[])
    if not isinstance(claim,dict) or not isinstance(files,list) or len(files)>5:raise ValueError("Invalid claim or attachment count")
    claim=dict(claim)
    claim["attachments"]=[]
    with TemporaryDirectory(prefix="sentinel-") as tmp:
        root=Path(tmp)
        for i,f in enumerate(files):
            if not isinstance(f,dict):raise ValueError("Invalid attachment")
            name=f.get("name","")
            content=f.get("content","")
            if not isinstance(name,str) or not isinstance(content,str) or len(content)>7_000_000:raise ValueError("Invalid attachment")
            ext=Path(name).suffix.lower()
            if ext not in {".pdf",".txt",".jpg",".jpeg",".png"}:raise ValueError("Unsupported attachment extension")
            try:raw=base64.b64decode(content,validate=True)
            except (ValueError,binascii.Error):raise ValueError("Invalid base64")
            if len(raw)>5_000_000:raise ValueError("Attachment exceeds 5 MB")
            safe="attachment-"+str(i)+ext
            (root/safe).write_bytes(raw)
            claim["attachments"].append(safe)
        return enrich(run(claim,load("policies.json"),root,root))

def audit(output):
    db=ROOT/"data/raw/audit.sqlite"
    db.parent.mkdir(parents=True,exist_ok=True)
    d=output["decision"]
    with sqlite3.connect(db) as con:
        con.execute("CREATE TABLE IF NOT EXISTS audit (id TEXT PRIMARY KEY, created TEXT, claim_id TEXT, decision TEXT, route TEXT, risk REAL, verified INTEGER)")
        con.execute("INSERT INTO audit VALUES (?,?,?,?,?,?,?)",(uuid.uuid4().hex,datetime.now(timezone.utc).isoformat(),d["claim_id"],d["decision"],d["route"],d["fraud_score"],int(output["verification"]["passed"])))
    return output

def history():
    db=ROOT/"data/raw/audit.sqlite"
    if not db.exists():return []
    with sqlite3.connect(db) as con:
        con.row_factory=sqlite3.Row
        return [dict(r) for r in con.execute("SELECT * FROM audit ORDER BY created DESC LIMIT 30")]
