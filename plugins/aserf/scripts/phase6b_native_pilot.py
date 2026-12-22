#!/usr/bin/env python3
"""Run only fresh synthetic repos via installed CLI, with bounded exact synthetic TTY confirmation."""
import argparse, errno, hashlib, json, os, pathlib, pty, re, selectors, subprocess, sys, time

OLD=b"def total(unit_cents, quantity):\n    return unit_cents + quantity\n"
NEW=b"def total(unit_cents, quantity):\n    return unit_cents * quantity\n"
PATTERN=re.compile(rb"Type exact confirmation: ((?:CONFIRM|INITIALIZE) (sha256:[a-f0-9]{64}))")
ENV={k:v for k,v in os.environ.items() if k not in ("PYTHONPATH","PYTHONHOME","GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_CONFIG_COUNT")}
ENV.update({"GIT_CONFIG_GLOBAL":"/dev/null","GIT_CONFIG_SYSTEM":"/dev/null","GIT_CONFIG_NOSYSTEM":"1","GIT_TERMINAL_PROMPT":"0"})
def must(v,msg):
    if not v:raise AssertionError(msg)
def canonical(a):return json.dumps(a,sort_keys=True,separators=(",",":"))
def digest(raw):return hashlib.sha256(raw).hexdigest()
def terminal(argv,want):
    master,slave=pty.openpty();proc=subprocess.Popen(argv,stdin=slave,stderr=slave,stdout=subprocess.PIPE,env=ENV);os.close(slave)
    out=b"";err=b"";match=False;sent=False;start=time.monotonic()
    try:
        with selectors.DefaultSelector() as s:
            s.register(master,selectors.EVENT_READ,"err");s.register(proc.stdout,selectors.EVENT_READ,"out")
            while s.get_map():
                if time.monotonic()-start>90:raise TimeoutError("No automatic retry.")
                for key,_ in s.select(.1):
                    try:b=os.read(key.fd,65536)
                    except OSError as e:
                        if e.errno!=errno.EIO:raise
                        b=b""
                    if not b:s.unregister(key.fileobj);continue
                    if key.data=="err":err+=b
                    else:out+=b
                    if len(out)+len(err)>4*1024*1024:raise RuntimeError("Bounded output exceeded.")
                    if not sent:
                        p=PATTERN.search(err)
                        if p:
                            match=p.group(2).decode()==want
                            os.write(master,(p.group(1) if match else b"DECLINE")+b"\n");sent=True
            return proc.wait(timeout=5),out,err,match
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
        proc.stdout.close();os.close(master)

class Driver:
    def __init__(self,cli,root,fp,case):self.cli=str(cli);self.root=root;self.fp=fp;self.case=case;self.task=None;self.rev=None;self.n=0
    def git(self,*args):
        return subprocess.check_output(["git","-C",str(self.root),"-c","core.hooksPath=/dev/null",*args],env=ENV,stderr=subprocess.PIPE)
    def call(self,args,expect=0,confirm=None):
        cmd=[self.cli,*args,"--json"];start=time.monotonic()
        if confirm is None:
            p=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,env=ENV,timeout=90);rc,out,err,matched=p.returncode,p.stdout,p.stderr,None
        else:rc,out,err,matched=terminal(cmd,confirm)
        try:body=json.loads(out)
        except ValueError:body={"text":out.decode("utf-8","replace")[:2048]}
        self.fp.write(canonical({"case":self.case,"args":args,"expected_exit":expect,"exit":rc,"preview_digest":confirm,"exact_match":matched,
                                 "seconds":round(time.monotonic()-start,5),"body":body,"stderr_sha256":digest(err)})+"\n");self.fp.flush()
        must(rc==expect,f"Unexpected CLI status {rc}, expected {expect}: {args[:2]}")
        must(confirm is None or matched is True,"Confirmation failed to match exact preview.")
        return body
    def confirm(self,args,expect=0):
        q=self.call(args+["--dry-run"]);return self.call(args+["--apply"],expect,confirm=q["proposal_digest"])
    def args(self,group,action,args):
        self.n+=1
        cmd=[group,"--root",str(self.root),"--request-id",f"native-pilot-{self.case}-{self.n}","--args-json",canonical(args)]
        if action:cmd+=["--action",action]
        if self.task:cmd+=["--task-id",self.task,"--expected-revision",str(self.rev)]
        return cmd
    def apply(self,action,args,expect=0):
        result=self.confirm(self.args("govern",action,args),expect);self.rev=result["task_revision"]
        if action=="task.create":self.task=result["data"]["task_id"]
        return result["data"]
    def transition(self,v):self.apply("task.transition",{"target_state":v,"reason":"Disposable fixture pilot"})
    def inspect(self,kind,args=None):return self.call(["inspect","--root",str(self.root),"--kind",kind,"--task-id",self.task,"--args-json",canonical(args or {})])
    def run(self,corrected):
        f=self.root/"fixture_app.py";f.write_bytes(OLD);self.git("init","-q","--object-format=sha1");self.git("add","fixture_app.py");self.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","-qm","Defective fixture")
        if corrected:f.write_bytes(NEW)
        initial=f.read_bytes();head=self.git("rev-parse","HEAD");index=(self.root/".git/index").read_bytes()
        self.confirm(["project","init","--root",str(self.root),"--name","Closed native pilot","--enable-synthetic-application"])
        self.apply("task.create",{"title":"Native fixture pilot","intent":"Verify only closed synthetic application","mode":"IMPLEMENT","risk":"R1"})
        self.transition("DISCOVERY")
        self.apply("scope.set",{"allowed_paths":["fixture_app.py"],"denied_paths":[],"allowed_operations":["read_workspace","write_aserf_state","native_verification"],"classification_limit":"INTERNAL","instructions_reviewed":True})
        self.transition("PLANNING")
        req=self.apply("requirement.upsert",{"kind":"functional","statement":"Fixture totals multiply","priority":"P0","acceptance_criteria":[{"criterion_id":"fixture-test","statement":"Native test evidence","required":True,"evidence_kind":"test"}]})["requirement_ref"]
        plan=self.apply("plan.draft",{"steps":[{"step_id":"step-1","title":"Check known function","depends_on":[],"affected_paths":["fixture_app.py"],"requirement_refs":[req],"verification_ids":["fixture-test"]}],"verification_ids":["fixture-test"],"rollback":"No source edit by ASERF"})["plan_ref"]
        self.transition("AWAITING_APPROVAL");self.apply("approval.grant",{"expires_in_hours":1});self.transition("APPROVED")
        snap=self.apply("repo.capture",{})["snapshot_ref"];assessment=self.inspect("synthetic-application")["assessment"]
        must(assessment["scope_status"]==("accepted-closed-fixture" if corrected else "unchanged-closed-fixture"),"Incorrect assessment.")
        args=self.args("verify",None,{"command_id":"synthetic.application","args":{},"timeout_seconds":5,"baseline_ref":snap})
        result=self.confirm(args,0 if corrected else 9);self.rev=result["task_revision"];data=result["data"]
        must(data["check_outcome"]==("pass" if corrected else "fail") and data["isolation_verified"] and not data["application_verified"],"Native result mismatch.")
        check=self.inspect("synthetic-application-run",{"ref":data["run_ref"]})
        must(check["validation"]["status"]=="current","Fresh check was not current.")
        status=self.call(["query","--root",str(self.root),"--tool","verify.status","--task-id",self.task,"--args-json",canonical({"plan_ref":plan}),"--json"])
        must(status["data"]["aggregate_outcome"]=="not_run","Arbitrary criterion wrongly passed.")
        must(f.read_bytes()==initial and (self.root/".git/index").read_bytes()==index and self.git("rev-parse","HEAD")==head,"Runtime modified application or Git state.")
        check_state=self.call(["state","check","--root",str(self.root),"--json"])
        must(check_state["data"]["consistent"],"Journal inconsistent before drift.")
        f.chmod(0o755)
        drift=self.inspect("synthetic-application-run",{"ref":data["run_ref"]})
        must(drift["validation"]["status"]=="stale","Mode drift did not stale receipt.")
        return {"case":self.case,"outcome":data["check_outcome"],"source_digest":assessment["working_digest"],"scope_status":assessment["scope_status"],
                "run_ref":data["run_ref"],"isolation_verified":data["isolation_verified"],"application_verified":False,"criterion_outcome":"not_run","drift_status":"stale","journal_consistent":True}
def main():
    p=argparse.ArgumentParser();p.add_argument("--cli",required=True);p.add_argument("--output",required=True);a=p.parse_args()
    cli=pathlib.Path(a.cli).resolve(strict=True);out=pathlib.Path(a.output).resolve()
    must(not out.exists(),"Output must be a new disposable root.");out.mkdir(parents=True)
    must(subprocess.check_output([str(cli),"--version"],env=ENV).strip()==b"0.6.0a1","Unexpected version")
    results=[]
    with (out/"cli-invocations.jsonl").open("x") as fp:
        for case,corrected in (("defective",False),("corrected",True)):
            root=out/case;root.mkdir();r=Driver(cli,root,fp,case).run(corrected);results.append(r);print(canonical(r),flush=True)
    (out/"summary.json").write_text(json.dumps(results,indent=2)+"\n")
    return 0
if __name__=="__main__":sys.exit(main())
