from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
from backend.core import load,run
from backend.intelligence import enrich
from backend.simulation import simulate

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
    return enrich(run(claim,load("policies.json")))

@app.post("/api/cases/{claim_id}/simulate")
def what_if(claim_id:str):
    claim=next((c for c in load("claims.json") if c["claim_id"]==claim_id),None)
    if claim is None: raise HTTPException(404,"Unknown synthetic case")
    return simulate(run(claim,load("policies.json"))["evidence_store"])
