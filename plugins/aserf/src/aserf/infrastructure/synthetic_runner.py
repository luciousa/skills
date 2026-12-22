"""Narrow, fixed synthetic command; never mount project data or run user/project code."""
from __future__ import annotations
import os
import selectors
import signal
import stat
import subprocess
import tempfile
import time
from pathlib import Path
from ..domain.jsoncodec import digest, digest_bytes, loads, canonical_bytes
from ..domain.errors import Unavailable

UNSHARE="/usr/bin/unshare"
PYTHON="/usr/bin/python3"
CAP=8192
WORKER=r'''
import ctypes, os, resource, sys, json, socket
# Read namespace identities before changing root.
ns={k:os.readlink("/proc/self/ns/"+k) for k in ("user","net","mnt","pid")}
outer=json.loads(sys.argv[2])
if any(ns[k]==outer[k] for k in ns): raise SystemExit(71)
if os.listdir(sys.argv[1]): raise SystemExit(71)
resource.setrlimit(resource.RLIMIT_CPU,(2,2))
resource.setrlimit(resource.RLIMIT_FSIZE,(0,0))
resource.setrlimit(resource.RLIMIT_NOFILE,(16,16))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
resource.setrlimit(resource.RLIMIT_AS,(128*1024*1024,128*1024*1024))
os.chroot(sys.argv[1]);os.chdir("/")
if os.listdir("/") or os.path.exists("/proc") or os.path.exists("/etc"):raise SystemExit(71)
libc=ctypes.CDLL(None,use_errno=True)
class Header(ctypes.Structure):_fields_=[("version",ctypes.c_uint32),("pid",ctypes.c_int)]
class Data(ctypes.Structure):_fields_=[("effective",ctypes.c_uint32),("permitted",ctypes.c_uint32),("inheritable",ctypes.c_uint32)]
h=Header(0x20080522,0);d=(Data*2)()
if libc.prctl(38,1,0,0,0)!=0 or libc.capset(ctypes.byref(h),ctypes.byref(d))!=0:raise SystemExit(71)
if libc.capget(ctypes.byref(h),ctypes.byref(d))!=0 or any(x.effective or x.permitted or x.inheritable for x in d):raise SystemExit(71)
try:os.chroot("/")
except PermissionError:pass
else:raise SystemExit(71)
# The fixed payload has no socket, file, subprocess or web operations.
# Verify independent namespaces and no available host filesystem.
x=int(sys.argv[3]);y=int(sys.argv[4])
outcome="pass" if x==y else "fail"
print(json.dumps({"isolation":"user-net-mount-pid-empty-chroot-capdrop-v1","outcome":outcome},sort_keys=True),flush=True)
raise SystemExit(0 if x==y else 1)
'''
ISOLATION="user-net-mount-pid-empty-chroot-capdrop-v1"

def identity(path):
    p=Path(path).resolve(strict=True)
    for x in (p,*p.parents):
        if x==Path("/") and os.path.ismount("/usr") and os.statvfs("/usr").f_flag & os.ST_RDONLY and p.is_relative_to("/usr"):
            continue  # Read-only mounted system tree is the trust boundary.
        st=x.stat()
        if st.st_mode&(stat.S_IWGRP|stat.S_IWOTH) or os.access(x,os.W_OK):
            raise Unavailable("Trusted system executable or ancestor is writable.")
    st=p.stat()
    if not stat.S_ISREG(st.st_mode) or st.st_mode&(stat.S_ISUID|stat.S_ISGID):raise Unavailable("Unsafe system executable.")
    if st.st_size>64*1024*1024:raise Unavailable("System executable identity bound exceeded.")
    return {"path":str(p),"digest":digest_bytes(p.read_bytes())}

def binding_for(worker):
    if os.name!="posix" or not Path("/proc/self/ns/net").exists():return None
    try:return {"launcher":identity(UNSHARE),"interpreter":identity(PYTHON),"worker_digest":digest(worker),"isolation":ISOLATION}
    except (OSError,Unavailable):return None

def executable_binding():return binding_for(WORKER)

def normalized(status,code=None,ms=0,**kw):
    outcome={"success":"pass","failed":"fail","blocked":"not_run","timeout":"unknown","interrupted":"unknown","unknown":"unknown","conflict":"unknown"}[status]
    if status=="failed" and code!=1:outcome="unknown"
    return {"execution_status":status,"check_outcome":outcome,"process_exit_code":code,"duration_ms":ms,
            "redacted":True,"truncated":False,"isolation_verified":status in ("success","failed") and code in (0,1),**kw}

def execute_fixed(args,timeout,binding):
    """Execute only after pending journal commit; no general runner fallback."""
    if set(args)!={"left","right"} or any(type(v) is not int or not 0<=v<=1000 for v in args.values()) or type(timeout) is not int or not 1<=timeout<=5:
        raise Unavailable("Invalid fixed synthetic command.")
    want="pass" if args["left"]==args["right"] else "fail"
    return _execute(WORKER,[str(args["left"]),str(args["right"])],timeout,binding,want,{"isolation":ISOLATION,"outcome":want},executable_binding)

def _execute(worker,worker_args,timeout,binding,want,expected_receipt,binding_check):
    # Private helper accepts only embedded worker definitions through fixed wrappers.
    if not Path(UNSHARE).is_file() or not Path(PYTHON).is_file():return normalized("blocked",reason="EXECUTABLE_MISSING")
    if binding is None or binding_check()!=binding:return normalized("blocked",reason="ISOLATION_UNAVAILABLE")
    start=time.monotonic();proc=None;buffers={"stdout":bytearray(),"stderr":bytearray()}
    ms=lambda:max(0,int((time.monotonic()-start)*1000))
    def kill():
        if proc is not None and proc.poll() is None:
            try:os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            proc.wait(timeout=2)
    try:
        outer={k:os.readlink("/proc/self/ns/"+k) for k in ("user","net","mnt","pid")}
        with tempfile.TemporaryDirectory(prefix="aserf-empty-") as empty:
            argv=[UNSHARE,"--user","--map-root-user","--net","--mount","--pid","--fork","--kill-child=SIGKILL","--mount-proc","--",PYTHON,"-I","-S","-B","-c",worker,empty,
                  canonical_bytes(outer).decode(),*worker_args]
            proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":"/usr/bin:/bin","LANG":"C","LC_ALL":"C"},cwd=empty,close_fds=True,start_new_session=True,shell=False)
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout,selectors.EVENT_READ,"stdout");sel.register(proc.stderr,selectors.EVENT_READ,"stderr")
                while sel.get_map():
                    remain=timeout-(time.monotonic()-start)
                    if remain<=0:
                        kill();return normalized("timeout",ms=ms(),reason="COMMAND_TIMEOUT")
                    for key,_ in sel.select(remain):
                        chunk=os.read(key.fileobj.fileno(),4096)
                        if not chunk:sel.unregister(key.fileobj);continue
                        buffers[key.data].extend(chunk)
                        if sum(map(len,buffers.values()))>CAP:
                            kill();return normalized("unknown",ms=ms(),reason="OUTPUT_LIMIT",truncated=True)
                rc=proc.wait(timeout=max(.01,timeout-(time.monotonic()-start)))
            if rc==71:return normalized("blocked",ms=ms(),reason="ISOLATION_UNAVAILABLE")
            if rc not in (0,1):return normalized("unknown",ms=ms(),reason="INVALID_RECEIPT")
            try:result=loads(bytes(buffers["stdout"]),max_bytes=CAP)
            except Exception:return normalized("unknown",ms=ms(),reason="INVALID_RECEIPT")
            if buffers["stderr"] or result!=expected_receipt or rc!=(0 if want=="pass" else 1):
                return normalized("unknown",ms=ms(),reason="INVALID_RECEIPT")
            return normalized("success" if rc==0 else "failed",rc,ms(),reason="SYNTHETIC_CHECK_PASS" if rc==0 else "SYNTHETIC_CHECK_FAIL")
    except (subprocess.TimeoutExpired,TimeoutError):kill();return normalized("timeout",ms=ms(),reason="COMMAND_TIMEOUT")
    except KeyboardInterrupt:kill();return normalized("interrupted",ms=ms(),reason="COMMAND_INTERRUPTED")
    except (OSError,Unavailable):
        launched=proc is not None;kill();return normalized("unknown" if launched else "blocked",ms=ms(),reason="INVALID_RECEIPT" if launched else "ISOLATION_UNAVAILABLE")
    finally:
        if proc is not None:
            if proc.poll() is None:kill()
            proc.stdout.close();proc.stderr.close()
