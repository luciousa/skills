"""Bounded Git metadata and scoped byte observations; no Git subprocess or object checkout."""
from __future__ import annotations
import hashlib
import os
import re
import stat
import struct
from pathlib import Path
from ..domain.errors import AserfError, Denied, Integrity, Invalid, Conflict, Unavailable
from ..domain.governance import current_scope, denied_path
from ..domain.context import risky
from ..domain.jsoncodec import digest, digest_bytes
from ..domain.path_rules import relative_parts
from .filesystem import no_link
from .instructions import inspect_instructions

MAX_INDEX=4*1024*1024
MAX_ENTRIES=10000
MAX_SCAN=2000
MAX_FILE=1048576
MAX_TOTAL=4*1024*1024
OID=re.compile(r"^[a-f0-9]{40}$")
REF=re.compile(r"^refs/heads/[A-Za-z0-9._/-]{1,200}$")
LITERAL=re.compile(r"^[A-Za-z0-9_. /-]{1,512}$")

def parse_index(data):
    """Git SHA-1 v2 index; unsupported layouts fail closed, no object reads."""
    if len(data)<32 or len(data)>MAX_INDEX or data[:4]!=b"DIRC" or hashlib.sha1(data[:-20]).digest()!=data[-20:]:
        raise Integrity("Git index integrity or bounds invalid.")
    ver,n=struct.unpack(">II",data[4:12])
    if ver!=2 or n>MAX_ENTRIES:raise Unavailable("Only bounded Git SHA-1 index v2 is supported.")
    pos=12;out={};folded=set();end=len(data)-20
    for _ in range(n):
        start=pos
        if pos+62>end:raise Integrity("Truncated Git index entry.")
        mode=struct.unpack(">I",data[pos+24:pos+28])[0]
        oid=data[pos+40:pos+60].hex()
        flags=struct.unpack(">H",data[pos+60:pos+62])[0];pos+=62
        if flags&0x7000:raise Unavailable("Extended or conflicted Git index entry unsupported.")
        stop=data.find(b"\0",pos,end)
        if stop<0 or stop-pos>1024 or (flags&0xfff)!=stop-pos:raise Integrity("Invalid Git index path.")
        try:path=data[pos:stop].decode("utf-8","strict");relative_parts(path)
        except (UnicodeError,AserfError):raise Unavailable("Unsupported Git index path.") from None
        if path.casefold() in folded:raise Unavailable("Case collision in Git index.")
        folded.add(path.casefold())
        pos=start+(((stop+1-start)+7)//8)*8
        if pos>end or any(data[stop:pos]):raise Integrity("Invalid Git index padding.")
        if mode not in (0o100644,0o100755,0o120000,0o160000):raise Unavailable("Unsupported Git index mode.")
        out[path]={"oid":oid,"mode":mode}
    while pos<end:
        if pos+8>end:raise Integrity("Truncated Git index extension.")
        tag=data[pos:pos+4];length=struct.unpack(">I",data[pos+4:pos+8])[0];pos+=8
        if not (65<=tag[0]<=90) or length>end-pos:raise Unavailable("Unsupported Git index extension.")
        pos+=length
    return out

def optional_read(g,name,limit):
    try:p=g.target(name,must_exist=False)
    except Integrity:
        # A missing parent is not a valid reason to silently ignore an unsafe path.
        raise
    if not os.path.lexists(p):return None
    return g.read(name,max_bytes=limit)

def head(g):
    data=g.read(".git/HEAD",max_bytes=1024).decode("ascii","strict").strip()
    if OID.fullmatch(data):return data,None
    if not data.startswith("ref: ") or not REF.fullmatch(data[5:]):raise Unavailable("Unsupported Git HEAD.")
    ref=data[5:];relative_parts(ref)
    try:raw=optional_read(g,".git/"+ref,1024)
    except Integrity:raw=None
    if raw is not None:
        oid=raw.decode("ascii","strict").strip()
        if not OID.fullmatch(oid):raise Integrity("Malformed Git ref.")
        return oid,digest(ref)
    packed=optional_read(g,".git/packed-refs",MAX_INDEX)
    if packed:
        for line in packed.decode("ascii","strict").splitlines():
            if line.startswith(("#","^")):continue
            parts=line.split(" ")
            if len(parts)!=2 or not OID.fullmatch(parts[0]):raise Integrity("Malformed packed refs.")
            if parts[1]==ref:return parts[0],digest(ref)
    return None,digest(ref)

def simple_ignores(g,scope,paths):
    """Recognize only literal root/info paths; unknown Git ignore semantics are explicit."""
    patterns=scope["denied_paths"]
    rules=[];unknown=False;meta=[]
    sources={".gitignore",".git/info/exclude"}
    for path in paths:
        for parent in Path(path).parents:
            if str(parent)!=".":sources.add(parent.as_posix()+"/.gitignore")
    for name in sorted(sources):
        if name!=".git/info/exclude" and denied_path(name,patterns):unknown=True;continue
        try:raw=optional_read(g,name,32768)
        except AserfError:unknown=True;continue
        if raw is None:continue
        meta.append(digest_bytes(raw))
        try:s=raw.decode("utf-8","strict")
        except UnicodeError:unknown=True;continue
        if risky(s):unknown=True;continue
        if name not in (".gitignore",".git/info/exclude"):
            if any(line.strip() and not line.lstrip().startswith("#") for line in s.splitlines()):unknown=True
            continue
        for line in s.splitlines():
            if not line or line.startswith("#"):continue
            v=line[1:] if line.startswith("/") else line
            dironly=v.endswith("/");v=v.rstrip("/")
            if not LITERAL.fullmatch(v) or v.strip()!=v or ".." in v.split("/") or v.startswith("!"):
                unknown=True;continue
            try:relative_parts(v)
            except AserfError:unknown=True;continue
            # A non-anchored single component may match at any depth.
            rules.append((v,dironly,not line.startswith("/") and "/" not in v))
    return rules,unknown,digest(meta)

def ignored(path,rules):
    for v,dironly,anywhere in rules:
        parts=path.split("/")
        if anywhere:
            if v in (parts[:-1] if dironly else parts):return True
        elif path.startswith(v+"/") or (not dironly and path==v):return True
    return False

def scan_names(g,scope):
    """Count/digest admitted worktree names & types only. No unscoped file bytes."""
    queue=[("",g.root)];rows=[];count=0;omitted=0;warnings=set()
    while queue:
        prefix,folder=queue.pop()
        if prefix:no_link(g.target(prefix.rstrip("/")),directory=True)
        try:
            with os.scandir(folder) as listing:
                for e in listing:
                    count+=1
                    if count>MAX_SCAN:raise Invalid("Repository directory inventory exceeds bound.","INPUT_LIMIT")
                    path=prefix+e.name
                    try:
                        relative_parts(path)
                        if denied_path(path,scope["denied_paths"]) or risky(path):
                            omitted+=1;continue
                        st=e.stat(follow_symlinks=False)
                    except (AserfError,OSError):omitted+=1;warnings.add("UNSAFE_PATH_OMITTED");continue
                    if stat.S_ISLNK(st.st_mode):
                        rows.append((path,"link"));warnings.add("LINK_OMITTED");continue
                    if stat.S_ISDIR(st.st_mode):
                        rows.append((path,"directory"));queue.append((path+"/",Path(e.path)))
                    elif stat.S_ISREG(st.st_mode) and st.st_nlink==1:rows.append((path,"file"))
                    else:rows.append((path,"special"));warnings.add("SPECIAL_FILE_OMITTED")
        except OSError:raise Integrity("Repository directory inventory interrupted.") from None
    folded=[p.casefold() for p,_ in rows]
    if len(set(folded))!=len(folded):raise Unavailable("Case-colliding worktree names.")
    return {"name_digest":digest([list(x) for x in sorted(rows)]),"entries":len(rows),"omitted":omitted,"warnings":sorted(warnings)}

def observe_once(project,p,t):
    if os.name!="posix":raise Unavailable("Repository observer currently supports POSIX only.")
    scope=current_scope(p,t)
    if "read_workspace" not in scope["allowed_operations"] or scope["classification_limit"]!="INTERNAL" or t["risk"] in ("R3","R4") or scope["risk"] in ("R3","R4") or t["risk"] in project.policy["blocked_risks"]:raise Denied("Repository observation requires admitted INTERNAL read scope and local risk.")
    report=inspect_instructions(project,p,t)
    if report["warnings"]:raise Denied("Unresolved instruction diagnostics block repository observation.")
    g=project.guard;g.current()
    try:no_link(g.target(".git"),directory=True)
    except AserfError:raise Unavailable("A conventional local .git directory is required.") from None
    try:idx=parse_index(g.read(".git/index",max_bytes=MAX_INDEX));oid,branch=head(g)
    except UnicodeError:raise Unavailable("Unsupported Git metadata encoding.") from None
    paths=scope["allowed_paths"];restrictive={**scope,"denied_paths":scope["denied_paths"]+report["restrictive_deny_union"]};rules,unknown,ignore_digest=simple_ignores(g,restrictive,paths)
    directory=scan_names(g,restrictive);entries=[];omitted=[];total=0
    for path in sorted(paths):
        if denied_path(path,scope["denied_paths"]+report["restrictive_deny_union"]) or risky(path):
            raise Denied("Repository source path denied.")
        row=idx.get(path)
        if row and row["mode"] in (0o120000,0o160000):omitted.append({"path":path,"reason":"UNSUPPORTED_GIT_ENTRY"});continue
        if not row and (unknown or ignored(path,rules)):
            if not unknown:
                entries.append({"path":path,"kind":"ignored","digest":None,"size_bytes":None})
            else:omitted.append({"path":path,"reason":"IGNORE_STATUS_UNKNOWN"})
            continue
        try:target=g.target(path,must_exist=False)
        except Integrity:omitted.append({"path":path,"reason":"PATH_MISSING_OR_UNREADABLE"});continue
        except AserfError:omitted.append({"path":path,"reason":"UNSAFE_PATH_OMITTED"});continue
        if not os.path.lexists(target):omitted.append({"path":path,"reason":"PATH_MISSING"});continue
        try:raw=g.read(path,max_bytes=min(project.config["limits"]["source_max_bytes"],MAX_FILE))
        except AserfError:omitted.append({"path":path,"reason":"UNSAFE_OR_OVERSIZED"});continue
        total+=len(raw)
        if total>MAX_TOTAL:raise Invalid("Repository scope byte budget exceeded.","INPUT_LIMIT")
        try:unsafe=risky(raw.decode("utf-8","strict"))
        except UnicodeError:unsafe=True
        if unsafe:omitted.append({"path":path,"reason":"POSSIBLE_SENSITIVE_OR_BINARY"});continue
        entries.append({"path":path,"kind":"tracked" if row else "untracked","digest":digest_bytes(raw),"size_bytes":len(raw)})
    return {"schema":"aserf.local-repository-observation/v1","project_id":project.project_id,"task_id":t["task_id"],"scope_digest":scope["digest"],
            "root_fingerprint":g.fingerprint,"head_commit":oid,"branch_digest":branch,"index_digest":digest(idx),"index_entries":len(idx),
            "directory":directory,"ignore_digest":ignore_digest,"ignore_status":"local-subset-unknown" if unknown else "local-literal-subset",
            "instruction_digest":report["digest"],"manifest":entries,"omitted":omitted,"completeness":"bounded"}

def observe_repository(project,p,t):
    first=observe_once(project,p,t);second=observe_once(project,p,t)
    if first!=second:raise Conflict("Repository changed during bounded observation.","SCOPE_DRIFT")
    return first
