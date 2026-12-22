#!/usr/bin/env python3
"""Installed CLI closed synthetic delivery; ephemeral keys, no private key persistence."""
import argparse,json,os,pathlib,subprocess,sys
from datetime import datetime,timezone,timedelta
from uuid import uuid4
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from phase6b_native_pilot import Driver,OLD,NEW,ENV,must,canonical,digest

def utc(d):return d.isoformat(timespec="microseconds").replace("+00:00","Z")
def main():
    p=argparse.ArgumentParser();p.add_argument("--cli",required=True);p.add_argument("--output",required=True);a=p.parse_args()
    cli=pathlib.Path(a.cli).resolve(strict=True);out=pathlib.Path(a.output).resolve();out.mkdir();root=out/"closed";root.mkdir()
    must(subprocess.check_output([str(cli),"--version"],env=ENV).strip()==b"0.6.0","Unexpected runtime")
    with (out/"cli-invocations.jsonl").open("x") as fp:
        d=Driver(cli,root,fp,"delivery")
        f=root/"fixture_app.py";f.write_bytes(OLD)
        d.git("init","-q","--object-format=sha1");d.git("add","fixture_app.py");d.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","-qm","Original fixture")
        head=d.git("rev-parse","HEAD");idx=(root/".git/index").read_bytes()
        d.confirm(["project","init","--root",str(root),"--name","Closed delivery pilot","--enable-synthetic-application"])
        contract=d.call(["inspect","--root",str(root),"--kind","fixture-contract"])
        d.apply("task.create",{"title":"Closed delivery","intent":"Deliver exact synthetic total correction","mode":"IMPLEMENT","risk":"R2"})
        d.transition("DISCOVERY")
        d.apply("scope.set",{"allowed_paths":["fixture_app.py"],"denied_paths":[],"allowed_operations":["read_workspace","write_aserf_state","mutate_application","native_verification"],"classification_limit":"INTERNAL","instructions_reviewed":True})
        d.transition("PLANNING")
        criteria=[{"criterion_id":"criterion-"+c["evidence_kind"],**c} for c in contract["criteria"]];ids=[c["criterion_id"] for c in criteria]
        req=d.apply("requirement.upsert",{"kind":contract["requirement_kind"],"statement":contract["requirement_statement"],"priority":"P0","acceptance_criteria":criteria})["requirement_ref"]
        d.apply("plan.draft",{"steps":[{"step_id":"fixture-step","title":"Deliver known fixture correction","affected_paths":["fixture_app.py"],"depends_on":[],"requirement_refs":[req],"verification_ids":ids}],"verification_ids":ids,"rollback":"Preserve displaced source; no automatic retry."})
        d.transition("AWAITING_APPROVAL");d.apply("approval.grant",{"expires_in_hours":1});d.transition("APPROVED")
        keys={r:Ed25519PrivateKey.generate() for r in ("approver","reviewer")}
        d.apply("fixture.enroll",{r+"_key":k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex() for r,k in keys.items()})
        def sign(action,role,**extra):
            now=datetime.now(timezone.utc)
            args={"issued_at":utc(now-timedelta(seconds=2)),"expires_at":utc(now+timedelta(minutes=20)),"nonce":uuid4().hex,**extra}
            subject=d.inspect("fixture-signing-subject",{"action":action,**args})["subject"]
            # The fixture canonical strings are ASCII; ensure_ascii=False matches ASERF.
            raw=json.dumps(subject,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
            args["signature"]=keys[role].sign(raw).hex()
            return args
        mutation=d.apply("fixture.mutate",sign("fixture.mutate","approver"))
        must(mutation["fixture_event"]=="mutated" and f.read_bytes()==NEW,"Mutation failed")
        verify=d.apply("fixture.verify",{});must(verify["fixture_event"]=="verified","Native verification failed")
        review=d.apply("fixture.review",sign("fixture.review","reviewer",disposition="approve"))
        trace=d.apply("fixture.trace",{});ready=d.apply("fixture.ready",{});complete=d.apply("fixture.complete",{})
        must(complete["application_verified"] and not complete["human_identity_verified"],"Incorrect completion claim")
        must(f.read_bytes()==NEW and d.git("rev-parse","HEAD")==head and (root/".git/index").read_bytes()==idx,"Unexpected Git or working state")
        retained=list((root/".aserf/runtime/fixture-effects").glob("*/retained-source"))
        must(len(retained)==1 and retained[0].read_bytes()==OLD,"Missing original source")
        status=d.inspect("fixture-status");must(status["task"]["state"]=="COMPLETED","Not completed")
        state=d.call(["state","check","--root",str(root)]);must(state["data"]["consistent"],"Inconsistent journal")
        result={"version":"0.6.0","case":"closed-synthetic-only","application_verified":True,"human_identity_verified":False,"task_state":"COMPLETED","task_id":d.task,
                "original_sha256":digest(OLD),"corrected_sha256":digest(NEW),"original_retained":True,"head_unchanged":True,"index_unchanged":True,
                "actual_native_outcome":verify["check_outcome"],"isolation_verified":verify["isolation_verified"],"journal_consistent":True,
                "mutated":mutation["changeset_ref"],"verification":verify["run_ref"],"completion":complete["completion_ref"],"cli_calls":sum(1 for _ in (out/"cli-invocations.jsonl").open())}
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n");print(canonical(result),flush=True)
if __name__=="__main__":main()
