from copy import deepcopy
from backend.core import load,run
from backend.simulation import simulate

def test_simulation_preserves_original():
    claim=load("claims.json")[2]
    store=run(claim,load("policies.json"))["evidence_store"]
    before=deepcopy(store)
    out=simulate(store)
    assert store==before
    assert out["hypothetical"]
    assert set(out["resolved_signals"])=={"amount_conflict","date_conflict"}
    assert out["decision"]["fraud_score"]==0

def test_missing_estimate_not_invented():
    store=run(load("claims.json")[1],load("policies.json"))["evidence_store"]
    out=simulate(store)
    assert not out["changes"]
    assert out["decision"]["route"]=="human_review"
