"""Bounded root and ancestor AGENTS.md metadata only; no instruction execution."""
import os,re
from ..domain.governance import current_scope,denied_path,validate_pattern
from ..domain.errors import AserfError
from ..domain.jsoncodec import digest,digest_bytes
from ..domain.context import sensitive_text,INJECTION,instruction_paths
DIRECTIVE=re.compile(r"^ASERF:DENY-PATH ([A-Za-z0-9_.*/?-]{1,240})$")
CONTROL=re.compile(r"ASERF:(?!DENY-PATH)")
def inspect_instructions(project,p,t):
    scope=current_scope(p,t) if t["scope_ref"] else None
    allowed=scope["allowed_paths"] if scope else [];patterns=project.policy["denied_paths"]+(scope["denied_paths"] if scope else []);paths=instruction_paths(allowed)
    records=[];union=set();warnings=set()
    if len(paths)>40:warnings.add("instruction-candidate-limit")
    for path in paths[:40]:
        rec={"path":path,"status":"missing","digest":None,"size_bytes":0,"deny_patterns":[],"flags":[]}
        try:
            if denied_path(path,patterns):
                rec.update(status="omitted",flags=["denied-path"])
            elif os.path.lexists(project.guard.target(path,must_exist=False)):
                raw=project.guard.read(path,max_bytes=min(32768,project.config["limits"]["source_max_bytes"]))
                s=raw.decode("utf-8",errors="strict")
                if sensitive_text(s):rec.update(status="omitted",flags=["possible-sensitive-content"])
                elif INJECTION.search(s) or CONTROL.search(s):rec.update(status="conflict",digest=digest_bytes(raw),size_bytes=len(raw),flags=["untrusted-authority-directive"])
                else:
                    deny=[];manual=False
                    for line in s.splitlines():
                        line=line.strip()
                        if not line or line.startswith("#"):continue
                        m=DIRECTIVE.fullmatch(line)
                        if m:pat=m.group(1);validate_pattern(pat);deny.append(pat)
                        elif line.startswith("ASERF:"):raise ValueError("unsupported")
                        else:manual=True
                    if len(deny)>20:raise ValueError("bound")
                    rec.update(status="review-required" if manual else "restrictive-only",digest=digest_bytes(raw),size_bytes=len(raw),deny_patterns=sorted(set(deny)),flags=["unstructured-data-not-authority"] if manual else []);union.update(deny)
        except (AserfError,UnicodeError,ValueError):rec.update(status="omitted",digest=None,size_bytes=0,deny_patterns=[],flags=["unsafe-unreadable-or-invalid"])
        records.append(rec)
        if rec["status"] in ("omitted","conflict","review-required"):warnings.add("manual-instruction-review-required")
    if any(denied_path(x,tuple(union)) for x in allowed):warnings.add("scope-conflicts-with-restrictive-instructions")
    result={"schema":"aserf.local-instruction-observation/v1","project_id":project.project_id,"task_id":t["task_id"],"scope_ref":t["scope_ref"],"candidates":records,"additional_count":max(0,len(paths)-40),"restrictive_deny_union":sorted(union),"warnings":sorted(warnings),"automatic_authority":False}
    result["digest"]=digest(result);return result
