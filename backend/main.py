from fastapi import FastAPI, HTTPException, Request
from starlette.concurrency import run_in_threadpool
import json
from fastapi.responses import FileResponse
from pathlib import Path
from backend.core import load,run
from backend.intelligence import enrich
from backend.simulation import simulate
from backend.workspace import analyze_upload,audit,history

app=FastAPI(title="VeriClaim Sentinel",version="0.1.0")
ROOT=Path(__file__).resolve().parents[1]

@app.get("/")
def home():
    return FileResponse(ROOT/"frontend/index.html")

@app.get("/api/health")
def health():
    return {"status":"ok","mode":"synthetic demonstration"}

@app.get("/api/cases")
def cases():
    return [{"claim_id":c["claim_id"],"incident":c["incident"]} for c in load("claims.json")]

@app.post("/api/cases/{claim_id}/analyze")
def analyze(claim_id:str):
    claim=next((c for c in load("claims.json") if c["claim_id"]==claim_id),None)
    if claim is None: raise HTTPException(404,"Unknown synthetic case")
    return audit(enrich(run(claim,load("policies.json"))))

@app.post("/api/cases/{claim_id}/simulate")
def what_if(claim_id:str):
    claim=next((c for c in load("claims.json") if c["claim_id"]==claim_id),None)
    if claim is None: raise HTTPException(404,"Unknown synthetic case")
    return simulate(run(claim,load("policies.json"))["evidence_store"])

@app.get("/api/policies")
def policies():
    return [p["policy_id"] for p in load("policies.json")]

@app.post("/api/upload")
async def upload(request:Request):
    raw=bytearray()
    async for chunk in request.stream():
        raw.extend(chunk)
        if len(raw)>35_000_000:raise HTTPException(413,"Payload too large")
    try:
        payload=json.loads(raw)
        return await run_in_threadpool(lambda:audit(analyze_upload(payload)))
    except (ValueError,TypeError,AttributeError) as exc:
        raise HTTPException(400,"Invalid synthetic claim or attachment") from exc

@app.get("/api/history")
def audit_history():
    return history()
