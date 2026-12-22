#!/usr/bin/env python3
"""Installed CLI same-head active repair and inert backup envelope migration."""
import argparse,json,pathlib
from phase6b_native_pilot import Driver,OLD,must,canonical,digest

def main():
    p=argparse.ArgumentParser();p.add_argument("--cli",required=True);p.add_argument("--output",required=True);a=p.parse_args()
    out=pathlib.Path(a.output).resolve();out.mkdir();root=out/"closed";root.mkdir()
    with (out/"cli-invocations.jsonl").open("x") as fp:
        d=Driver(pathlib.Path(a.cli).resolve(strict=True),root,fp,"recovery")
        (root/"fixture_app.py").write_bytes(OLD)
        d.git("init","-q","--object-format=sha1");d.git("add","fixture_app.py");d.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","-qm","Original fixture")
        d.confirm(["project","init","--root",str(root),"--name","Closed recovery pilot","--enable-synthetic-application"])
        d.apply("task.create",{"title":"Synthetic metadata","intent":"Repair known synthetic journal only","mode":"PLAN_ONLY","risk":"R1"})
        b=d.confirm(["state","backup","--root",str(root),"--ref","backup-original"])
        m=d.confirm(["state","migrate-backup","--root",str(root),"--ref","backup-original","--target","migration-pilot"])
        must(m["semantic_replay_verified"] and m["transformed"] and not m["live_activation"],"Migration did not verify")
        mi=d.call(["state","migration-inspect","--root",str(root),"--target","migration-pilot"])
        must(mi==m,"Migration inspection changed")
        record=next((root/".aserf/runtime/commits").glob("*/record-00.json"));before=record.read_bytes()
        record.write_bytes(b"Synthetic deliberately damaged record")
        r=d.confirm(["state","repair-active","--root",str(root),"--ref","backup-original","--target","repair-pilot"])
        retained=root/r["retained_generation"]/record.relative_to(root/".aserf/runtime/commits")
        must(r["active_repaired"] and record.read_bytes()==before and retained.read_bytes()==b"Synthetic deliberately damaged record","Repair/retention failed")
        status=d.call(["state","check","--root",str(root)])
        must(status["data"]["consistent"],"Repaired journal inconsistent")
        must(r["head_digest"]==m["head_digest"],"Repair head changed")
        result={"case":"closed-synthetic-recovery","active_repaired":True,"retained_damage":True,"journal_consistent":True,"same_head":True,
                "backup_manifest_digest":b["manifest_digest"],"migration":m,"repair_receipt":r["receipt"],
                "cli_calls":sum(1 for _ in (out/"cli-invocations.jsonl").open())}
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n");print(canonical(result),flush=True)
if __name__=="__main__":main()
