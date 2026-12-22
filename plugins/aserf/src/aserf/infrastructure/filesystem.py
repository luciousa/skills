"""Conservative local path admission; not an OS sandbox or TOCTOU guarantee."""
from __future__ import annotations
import os
import stat
import re
from pathlib import Path
from ..domain.errors import Invalid, Denied, Conflict, Integrity
from ..domain.jsoncodec import digest
from ..domain.path_rules import relative_parts

def is_link(st: os.stat_result) -> bool:
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st,"st_file_attributes",0) & getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400))

def no_link(path: Path, *, directory: bool | None=None) -> os.stat_result:
    try: st=path.lstat()
    except OSError as exc: raise Integrity("Required local path is missing or inaccessible.") from exc
    if is_link(st): raise Denied("Symbolic link or reparse point is not allowed.")
    if directory is True and not stat.S_ISDIR(st.st_mode):
        raise Denied("Expected a real local directory.")
    if directory is False and (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1):
        raise Denied("Special or multiply-linked file is not allowed.")
    return st

def canonical_root(value: str | Path) -> Path:
    try:
        s=os.fspath(value)
        if not s or any(ord(c)<32 for c in s) or s.startswith(("\\\\","//")):
            raise Denied("Network or ambiguous project root is not supported.")
        # Disallow backslash/drive spelling on POSIX, drive-relative roots on Windows.
        if os.name!="nt" and ("\\" in s or re.match(r"^[A-Za-z]:",s)):
            raise Denied("Foreign-platform or ambiguous project root.")
        if os.name=="nt" and re.match(r"^[A-Za-z]:[^\\/]",s):
            raise Denied("Drive-relative project root is not supported.")
        if ".." in Path(s).parts: raise Denied("Ambiguous parent traversal in project root.")
        p=Path(os.path.abspath(s))
        # Check all existing path components, not just the leaf.
        for part in (*reversed(p.parents),p): no_link(part,directory=True)
        resolved=p.resolve(strict=True)
        if os.path.normcase(str(p))!=os.path.normcase(str(resolved)):
            raise Denied("Project root alias is not supported.")
        if resolved==Path(resolved.anchor): raise Denied("Filesystem root cannot be registered.")
        return resolved
    except (Invalid,Denied,Integrity): raise
    except (OSError,ValueError) as exc: raise Invalid("Invalid or inaccessible project root.") from exc

def fingerprint(root: Path) -> str:
    st=no_link(root,directory=True)
    return digest({"domain":"aserf.root-identity/v1","path":os.path.normcase(str(root)),
                   "device":int(st.st_dev),"inode":int(st.st_ino)})

def _case_check(parent: Path, name: str) -> None:
    # Reject differing case aliases on all platforms to keep portable behavior.
    try:
        with os.scandir(parent) as entries:
            for index, entry in enumerate(entries):
                if index>=100000: raise Invalid("Directory path inspection exceeds the safety bound.", "INPUT_LIMIT")
                if entry.name.casefold()==name.casefold() and entry.name!=name:
                    raise Denied("Case-ambiguous path component.")
    except OSError as exc: raise Integrity("Unable to inspect path boundary.") from exc

class PathGuard:
    def __init__(self, root: str | Path):
        self.root=canonical_root(root)
        self.fingerprint=fingerprint(self.root)
    def current(self) -> None:
        if fingerprint(canonical_root(self.root))!=self.fingerprint:
            raise Denied("Registered project root identity changed.","POLICY_PROJECT_MISMATCH")
    def target(self, relative: str, *, must_exist: bool=True, allow_root: bool=False) -> Path:
        parts=relative_parts(relative,allow_root=allow_root)
        self.current()
        current=self.root
        for i, part in enumerate(parts):
            _case_check(current,part)
            child=current/part
            last=i==len(parts)-1
            if not os.path.lexists(child):
                if not must_exist and last: return child
                raise Integrity("Required project-relative path is missing.")
            no_link(child,directory=None if last else True)
            if last:
                st=child.lstat()
                if not (stat.S_ISDIR(st.st_mode) or (stat.S_ISREG(st.st_mode) and st.st_nlink==1)):
                    raise Denied("Special or multiply-linked file is not allowed.")
            current=child
        try: current.resolve(strict=True).relative_to(self.root)
        except (OSError, ValueError) as exc: raise Denied("Path is outside the registered project.") from exc
        return current
    def read(self, relative: str, *, max_bytes: int) -> bytes:
        p=self.target(relative)
        checked=no_link(p,directory=False)
        if checked.st_size>max_bytes: raise Invalid("File exceeds the configured read bound.","INPUT_LIMIT")
        flags=os.O_RDONLY|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_BINARY",0)|getattr(os,"O_NONBLOCK",0)
        try:
            fd=os.open(p,flags)
            with os.fdopen(fd,"rb") as f:
                actual=os.fstat(f.fileno())
                if (not stat.S_ISREG(actual.st_mode) or actual.st_nlink!=1 or
                    (actual.st_dev,actual.st_ino)!=(checked.st_dev,checked.st_ino)):
                    raise Denied("File identity changed before reading.")
                content=f.read(max_bytes+1)
                if len(content)>max_bytes: raise Invalid("File exceeds the configured read bound.","INPUT_LIMIT")
                return content
        except (Denied,Invalid): raise
        except OSError as exc: raise Integrity("Unable to read approved local file.") from exc
    def mkdir_new(self, relative: str) -> Path:
        path=self.target(relative,must_exist=False)
        try: path.mkdir(mode=0o700,exist_ok=False)
        except FileExistsError as exc: raise Conflict("Target directory already exists; no overwrite.") from exc
        except OSError as exc: raise Integrity("Unable to create local state directory.") from exc
        return path
    def write_new(self, relative: str, data: bytes) -> None:
        path=self.target(relative,must_exist=False)
        try:
            flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_BINARY",0)
            fd=os.open(path,flags,0o600)
            with os.fdopen(fd,"wb") as f:
                f.write(data);f.flush();os.fsync(f.fileno())
        except FileExistsError as exc: raise Conflict("Target file already exists; no overwrite.") from exc
        except OSError as exc: raise Integrity("Unable to write local state file.") from exc

def sync_dir(path: Path) -> bool:
    """Directory fsync on POSIX; unsupported environments not claimed durable."""
    if os.name=="nt": return False
    try:
        fd=os.open(path,os.O_RDONLY|getattr(os,"O_DIRECTORY",0)|getattr(os,"O_NOFOLLOW",0))
        try: os.fsync(fd)
        finally: os.close(fd)
        return True
    except OSError as exc: raise Integrity("Directory synchronization failed.") from exc
