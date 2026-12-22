#!/usr/bin/env python3
"""Copy reviewed skill directories to a selected repo or personal skills path.
Dry run by default; never overwrite. Python 3.9+, stdlib, no network.
"""
import argparse, shutil, sys
from pathlib import Path
PLATFORMS={"shared":".agents/skills","github-copilot":".github/skills","claude-code":".claude/skills","codex":".agents/skills","antigravity":".agents/skills","gemini-cli":".gemini/skills"}
USER={"shared":".agents/skills","github-copilot":".copilot/skills","claude-code":".claude/skills","codex":".agents/skills","gemini-cli":".gemini/skills"}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--platform",choices=PLATFORMS,default="shared")
    s=ap.add_mutually_exclusive_group(required=True); s.add_argument("--repo",type=Path); s.add_argument("--personal",action="store_true")
    ap.add_argument("--apply",action="store_true",help="Required to copy; default dry run")
    a=ap.parse_args()
    if a.personal and a.platform not in USER: ap.error("Personal Antigravity path varies; use app customization or repo install.")
    source=Path(__file__).resolve().parent/"ferpa-engineering-audit"/"skills"
    base=Path.home() if a.personal else a.repo.expanduser().resolve()
    if not base.is_dir(): ap.error("Base must already exist")
    dest=base/(USER[a.platform] if a.personal else PLATFORMS[a.platform])
    if any(p.is_symlink() for p in [dest,*dest.parents] if p.exists()): ap.error("Destination or ancestor is symlink; review and install manually")
    skills=sorted(p for p in source.iterdir() if (p/"SKILL.md").is_file())
    if len(skills)!=18: ap.error("Package incomplete")
    existing=[p.name for p in skills if (dest/p.name).exists() or (dest/p.name).is_symlink()]
    print(f"{'APPLY' if a.apply else 'DRY RUN'}: {len(skills)} skills → {dest}")
    if existing: print("Refusing to overwrite existing skills: "+", ".join(existing),file=sys.stderr); return 2
    for p in skills: print(p.name)
    if a.apply:
        dest.mkdir(parents=True,exist_ok=True)
        for p in skills: shutil.copytree(p,dest/p.name,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
        print("Copied. Restart/reload client and test discovery. No application code changed.")
    else: print("No changes. Review, then rerun with --apply.")
    return 0
if __name__=="__main__": raise SystemExit(main())
