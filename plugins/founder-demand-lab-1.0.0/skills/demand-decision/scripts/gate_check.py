#!/usr/bin/env python3
"""Offline structural stage gate checker. Never verifies facts or grants approval."""
import argparse
import json
from pathlib import Path

SCOPES={
 "research":("G0",),
 "validation_test":("G0","G1"),
 "limited_pilot":("G0","G1","G2"),
 "substantial_build":("G0","G1","G2","G3","G4"),
 "public_launch":("G0","G1","G2","G3","G4","G5"),
 "scale":("G0","G1","G2","G3","G4","G5","G6")
}
MODELS={"subscription","one_off","usage","ads","hybrid"}
def assess(data):
    if not isinstance(data,dict): raise ValueError("input must be object")
    model=data.get("model"); scope=data.get("scope"); gates=data.get("gates")
    if model not in MODELS or scope not in SCOPES or not isinstance(gates,dict):
        raise ValueError("model and scope must be known; gates must be object")
    blockers=[]; passed=[]
    for gate in SCOPES[scope]:
        r=gates.get(gate)
        if not isinstance(r,dict):
            blockers.append({"gate":gate,"reason":"missing"}); continue
        v=r.get("status")
        if v not in {"pass","fail","unknown"}: raise ValueError(f"{gate}: invalid status")
        ids=r.get("evidence_ids")
        if v!="pass": blockers.append({"gate":gate,"reason":v}); continue
        if not isinstance(ids,list) or not ids or not all(isinstance(i,str) and i.strip() for i in ids):
            blockers.append({"gate":gate,"reason":"pass without evidence IDs"}); continue
        if any(not isinstance(r.get(k),str) or not r[k].strip() or r[k].strip().lower() in {"unknown","tbd","n/a"} for k in ("actual","threshold")):
            blockers.append({"gate":gate,"reason":"pass without explicit threshold and actual"}); continue
        passed.append(gate)
    return {"model":model,"scope":scope,"structural_status":"BLOCKED" if blockers else "REQUIRES_HUMAN_EVIDENCE_REVIEW",
            "passed_fields":passed,"blockers":blockers,"automatic_authorization":False,
            "notice":"This only validates supplied fields. It cannot validate evidence IDs, actual payments, ad earnings, thresholds, source truth, economics, risk, or user approval. Never execute or recommend substantial build on this result alone."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path);p.add_argument("--out",type=Path)
    a=p.parse_args()
    try: r=assess(json.loads(a.input.read_text(encoding="utf-8")))
    except (ValueError,OSError,json.JSONDecodeError) as e:p.error(str(e))
    s=json.dumps(r,indent=2)+"\n"
    if a.out: a.out.write_text(s,encoding="utf-8")
    else: print(s,end="")
if __name__=="__main__":main()
