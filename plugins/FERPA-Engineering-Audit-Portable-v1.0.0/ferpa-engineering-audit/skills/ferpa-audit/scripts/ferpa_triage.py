#!/usr/bin/env python3
"""Read-only, offline source-line triage. Never prints matched content or raw values.
Not a SAST engine, FERPA determination, or authorization to send repository data to an AI.
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys

EXTS = {".cs", ".fs", ".vb", ".java", ".kt", ".go", ".rs", ".py", ".rb", ".php", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".vue", ".svelte", ".sql", ".html", ".xml", ".yaml", ".yml", ".tf", ".bicep", ".toml", ".sh", ".ps1"}
SKIP = {".git", ".svn", ".hg", "node_modules", "vendor", "dist", "build", "bin", "obj", "target", ".venv", "venv", "__pycache__", "fixtures", "testdata", "test-data", "datasets", "data", "dumps", "uploads", "backups", "logs", "secrets", "credentials", "keys", ".agents", ".claude", ".github", ".gemini", ".codex", ".agent", "ferpa-engineering-audit"}
SENSITIVE = re.compile(r"(^|[._-])(secret|secrets|credential|credentials|private|dump|backup|token|tokens|key|keys|password|passwords)[._-]", re.I)
PII = r"\b(?:student(?:_?id|_?name)|ssn|social_?security|date_?of_?birth|birth_?date|education_?record|grade_?book|assessment_?score|student_?email|learner_?id)\b"
RULES = [
    ("T-01", "F-02", "Possible student-record field", PII),
    ("T-02", "F-10", "Potential public or anonymous route", r"\b(?:AllowAnonymous|permitAll|AllowAnyOrigin|allow_anonymous|AllowAny|public_read|public-read)\b"),
    ("T-03", "F-10", "Review record lookup for object and tenant enforcement", r"\b(?:FindAsync|FirstOrDefaultAsync|SingleOrDefaultAsync|findUnique|findOne|findById|getById|GetStudentById|SELECT\s+\*)\b"),
    ("T-04", "F-19", "Review network transfer destinations and authorization", r"\b(?:HttpClient|PostAsync|fetch\s*\(|axios\.|requests\.(?:post|get)|httpx\.|webhook|send_mail|SendGrid)"),
    ("T-05", "E-03", "Review AI, embeddings or model provider egress", r"\b(?:OpenAI|AzureOpenAI|Anthropic|Gemini|Bedrock|chat\.completions|responses\.create|embeddings?|vectorstore|llm|ollama)\b"),
    ("T-06", "E-06", "Review diagnostics, logging and tracking", r"\b(?:console\.log|LogInformation|LogDebug|logger\.(?:info|debug|error)|logging\.(?:info|debug|error)|Sentry|sessionReplay|analytics\.track|trackEvent|ApplicationInsights)\b"),
    ("T-07", "F-16", "Review directory, opt-out or publicly shared data", r"\b(?:directory_?information|opt_?out|public_?link|share_?link|presigned_?url|signed_?url|anonymous_?access)\b"),
    ("T-08", "F-07", "Review consent and disclosure path", r"\b(?:consent|disclosure|redisclosure|legitimate_?interest|school_?official)\b"),
    ("T-09", "F-17", "Review pseudonymization or disclosure avoidance", r"\b(?:sha256|sha512|hashlib|HMAC|pseudonym|deidentify|de_identif\w*|suppress\w*|groupBy|GROUP\s+BY)\b"),
    ("T-10", "E-02", "Review deletion, retention, archiving or hold", r"\b(?:retention|DELETE\s+FROM|deleteMany|RemoveRange|soft_delete|purge|archive|legal_?hold|backup)\b"),
    ("T-11", "F-10", "Review exports and bulk download", r"\b(?:ExportToExcel|ExportCsv|export_?csv|to_csv|xlsx|CSVWriter|FileResult|download_?all|bulk_?export)\b"),
    ("T-12", "E-01", "Review insecure transport or certificate override", r"\b(?:DangerousAcceptAnyServerCertificateValidator|rejectUnauthorized\s*:\s*false|verify\s*=\s*False|TrustServerCertificate\s*=\s*true)\b"),
    ("T-13", "E-01", "Review permissive CORS or exposed cloud storage", r"\b(?:Access-Control-Allow-Origin|AllowAnyOrigin|allow_origins|publicAccess|allowBlobPublicAccess|public_access_block)\b")
]
COMPILED = [(a,b,c,re.compile(d,re.I)) for a,b,c,d in RULES]
def scan(root: Path, *, max_files: int=5000, max_bytes: int=300000):
    root = root.resolve(strict=True)
    if not root.is_dir(): raise ValueError("source root must be a directory")
    findings, errors = [], []
    counts = {"files_read":0,"files_skipped":0,"directories_skipped":0,"unreadable":0,"candidate_hits":0}
    stopped = False
    def walk_error(_error):
        counts["unreadable"] += 1
    for base, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
        keep = []
        for d in sorted(dirs):
            p = Path(base)/d
            if d.startswith(".") or d.lower() in SKIP or p.is_symlink():
                counts["directories_skipped"] += 1
            else: keep.append(d)
        dirs[:] = keep
        for name in sorted(files):
            p = Path(base)/name
            rel = p.relative_to(root).as_posix()
            if p.is_symlink() or name.startswith(".") or p.suffix.lower() not in EXTS or SENSITIVE.search(name) or (p.suffix.lower()==".sql" and re.search(r"student|roster|record|assessment|seed|export",name,re.I)):
                counts["files_skipped"] += 1
                continue
            if counts["files_read"] >= max_files:
                stopped=True; break
            try:
                if not p.is_file() or p.stat().st_size > max_bytes:
                    counts["files_skipped"] += 1; continue
                with p.open("rb") as fh: raw=fh.read(max_bytes+1)
                if len(raw)>max_bytes or b"\x00" in raw:
                    counts["files_skipped"] += 1; continue
                body=raw.decode("utf-8")
            except (OSError,UnicodeError):
                counts["unreadable"] += 1
                continue
            counts["files_read"] += 1
            for i,line in enumerate(body.splitlines(), 1):
                for rule,control,title,pattern in COMPILED:
                    if pattern.search(line):
                        counts["candidate_hits"] += 1
                        findings.append({"rule_id":rule,"control_id":control,"candidate":title,"path":rel,"line":i,"status":"POTENTIAL GAP","evidence":"heuristic only; review local code and data flow"})
        if stopped: break
    return {"tool":"ferpa-triage","version":"1.0.0","verdict":"NONE","coverage":counts,
            "truncated_by_file_limit":stopped,"max_files":max_files,"max_bytes_per_file":max_bytes,
            "limitations":["Candidates may be false positives; no parsing, call graph, or data flow analysis.",
              "Source extensions only; hidden paths, data-like filenames, data files and specified directories are skipped; manually review sanitized omitted code/config.",
              "No network, production, contracts, runtime, policy, or tests assessed; no negative result establishes compliance.",
              "Paths themselves may be sensitive; review report locally before sharing."],"findings":findings}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path,help="Explicit authorized sanitized source directory; do not scan real records or secrets")
    p.add_argument("--acknowledge-sanitized",action="store_true",help="Confirm scope and that source contains no real student data or secrets")
    p.add_argument("--max-files",type=int,default=5000)
    p.add_argument("--max-bytes",type=int,default=300000)
    a=p.parse_args()
    if not a.acknowledge_sanitized: p.error("Requires --acknowledge-sanitized")
    if not 1<=a.max_files<=50000 or not 1<=a.max_bytes<=2000000: p.error("Limits out of range")
    try: result=scan(a.root,max_files=a.max_files,max_bytes=a.max_bytes)
    except (OSError,ValueError): print("Error: cannot scan supplied root",file=sys.stderr); return 2
    print(json.dumps(result,indent=2,ensure_ascii=True))
    return 0
if __name__=="__main__": raise SystemExit(main())
