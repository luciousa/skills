"""Strict finite fixture admission; no Git subprocess, no unknown source reads."""
from __future__ import annotations
import hashlib, os, stat, zlib
from ..domain.errors import Denied, Integrity, Conflict, Unavailable
from ..domain.governance import current_scope, denied_path
from ..domain.synthetic_application import COMMAND, PATH, ORIGINAL, SOURCES, DIGESTS
from ..domain.jsoncodec import digest, digest_bytes
from .repository import parse_index, head, MAX_INDEX
from .filesystem import no_link

def blob_oid(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def loose(g, oid, kind, limit=8192):
    if len(oid)!=40 or any(c not in "0123456789abcdef" for c in oid):raise Integrity("Invalid fixture object id.")
    packed=g.read(".git/objects/"+oid[:2]+"/"+oid[2:],max_bytes=limit)
    try:
        decoder=zlib.decompressobj();raw=decoder.decompress(packed,limit+1)
        if len(raw)>limit or not decoder.eof or decoder.unconsumed_tail or decoder.unused_data:raise ValueError()
    except (ValueError,zlib.error):raise Integrity("Fixture object malformed or exceeds bound.") from None
    if hashlib.sha1(raw).hexdigest()!=oid:raise Integrity("Fixture object hash mismatch.")
    header,sep,body=raw.partition(b"\0")
    if not sep or header!=kind.encode()+b" "+str(len(body)).encode():raise Integrity("Fixture object kind or size mismatch.")
    return body

def root_assessment(g):
    """Only exact root entries, fixed old Git tree, index and known working bytes."""
    g.current()
    expected={".git",PATH}
    # Initialized-project calls additionally see private journal; root is not scanned through it.
    with os.scandir(g.root) as listing:
        names=set()
        for n,entry in enumerate(listing):
            if n>=3 or entry.name not in {".git",".aserf",PATH}:raise Denied("Unexpected worktree entry; closed fixture assessment blocked.")
            names.add(entry.name)
    if not expected<=names:raise Denied("Fixture path missing or renamed.")
    no_link(g.target(".git"),directory=True)
    if ".aserf" in names:no_link(g.target(".aserf"),directory=True)
    for path in (".git/commondir",".git/gitdir",".git/shallow",".git/info/grafts",".git/objects/info/alternates"):
        # Standard Git init includes info directories; missing or unsupported layouts fail closed.
        if os.path.lexists(g.root/path):raise Denied("Unsupported Git layout or object indirection.")
    idx_raw=g.read(".git/index",max_bytes=MAX_INDEX)
    idx=parse_index(idx_raw)
    old=blob_oid(ORIGINAL)
    if idx!={PATH:{"oid":old,"mode":0o100644}}:raise Denied("Staged change, unsupported entry, or fixture index mismatch.")
    h,branch=head(g)
    if h is None:raise Denied("Fixture requires committed original tree.")
    commit=loose(g,h,"commit")
    line=commit.split(b"\n",1)[0]
    if not line.startswith(b"tree ") or len(line)!=45:raise Integrity("Fixture HEAD tree missing.")
    tree_oid=line[5:].decode("ascii","strict")
    tree=loose(g,tree_oid,"tree")
    if tree!=b"100644 "+PATH.encode()+b"\0"+bytes.fromhex(old):raise Denied("Fixture HEAD tree is not exact original.")
    if loose(g,old,"blob")!=ORIGINAL:raise Integrity("Fixture original blob mismatch.")
    st=no_link(g.target(PATH),directory=False)
    if st.st_mode&(stat.S_IXUSR|stat.S_IXGRP|stat.S_IXOTH):raise Denied("Fixture executable mode change blocked.")
    raw=g.read(PATH,max_bytes=512)
    variant=next((k for k,v in SOURCES.items() if raw==v),None)
    if variant is None:raise Denied("Unrecognized application bytes; no execution admitted.")
    return {"schema":"aserf.closed-application-fixture/v1","root_fingerprint":g.fingerprint,"head_commit":h,"tree_oid":tree_oid,"branch_digest":branch,
            "index_sha256":digest_bytes(idx_raw),"original_blob_oid":old,"working_digest":DIGESTS[variant],"variant":variant,
            "scope_path":PATH,"change":"modified" if variant=="corrected" else "unchanged",
            "scope_status":"accepted-closed-fixture" if variant=="corrected" else "unchanged-closed-fixture",
            "staged_change":False,"unexpected_entries":False,"app_bytes":len(raw)}

def observe_application(project,p,t):
    s=current_scope(p,t)
    if project.config["profiles"]!=["generic"] or COMMAND not in project.policy["allowed_command_ids"] or t["mode"]!="IMPLEMENT":
        raise Denied("Explicit synthetic application project and IMPLEMENT task required.")
    if s["allowed_paths"]!=[PATH] or denied_path(PATH,s["denied_paths"]) or s["classification_limit"]!="INTERNAL" or not {"read_workspace","write_aserf_state","native_verification"}<=set(s["allowed_operations"]):
        raise Denied("Exact fixture path and native verification scope required.")
    a=root_assessment(project.guard);b=root_assessment(project.guard)
    if a!=b:raise Conflict("Closed fixture drift during assessment.","SCOPE_DRIFT")
    return a
