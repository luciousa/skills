"""Fixed application-native test worker using the same verified isolation boundary."""
from ..domain.synthetic_application import SOURCES,DIGESTS
from ..domain.errors import Unavailable
from .synthetic_runner import WORKER, ISOLATION, binding_for, _execute

# Import hashing before chroot. Worker contains the exact allowlist, no shell,
# no passed source path or arbitrary code. Only an enumerated variant is passed.
PREFIX=WORKER.split("# The fixed payload has no socket",1)[0].replace(
    "import ctypes, os, resource, sys, json, socket","import ctypes, os, resource, sys, json, socket, hashlib")
APP_WORKER=PREFIX+f"""
sources={SOURCES!r}
variant=sys.argv[3]
if variant not in sources:raise SystemExit(71)
raw=sources[variant]
ns={{"__builtins__":{{}}}}
exec(compile(raw,"fixture_app.py","exec"),ns)
tests=((250,3,750),(0,5,0),(7,1,7),(12,0,0))
passed=sum(ns["total"](unit,qty)==expected for unit,qty,expected in tests)
outcome="pass" if passed==len(tests) else "fail"
print(json.dumps({{"isolation":{ISOLATION!r},"outcome":outcome,"source_digest":"sha256:"+hashlib.sha256(raw).hexdigest(),
                 "tests":len(tests),"passed":passed}},sort_keys=True),flush=True)
raise SystemExit(0 if outcome=="pass" else 1)
"""
def application_binding():return binding_for(APP_WORKER)

def expected(variant):
    if variant not in SOURCES:raise Unavailable("Application variant unavailable.")
    return "pass" if variant=="corrected" else "fail"

def execute_application(variant,timeout,binding):
    want=expected(variant)
    if type(timeout) is not int or not 1<=timeout<=5:raise Unavailable("Application timeout invalid.")
    # All four assertions fail for the original; all pass for the correction.
    receipt={"isolation":ISOLATION,"outcome":want,"source_digest":DIGESTS[variant],"tests":4,"passed":4 if want=="pass" else 0}
    return _execute(APP_WORKER,[variant],timeout,binding,want,receipt,application_binding)
