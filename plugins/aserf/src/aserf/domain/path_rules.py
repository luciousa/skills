"""Pure lexical project-relative path admission rules."""
import re
from .errors import Invalid, Denied

_RESERVED = re.compile(r"^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)",re.I)
def relative_parts(value: str, *, allow_root: bool=False) -> tuple[str,...]:
    if not isinstance(value,str) or not value or len(value)>1024:
        raise Invalid("Invalid project-relative path.")
    if value=="." and allow_root: return ()
    if any(ord(c)<32 or ord(c)==127 or c in '\\:<>"|?*' for c in value) or value.startswith("/"):
        raise Denied("Ambiguous, absolute, device or unsafe relative path.")
    parts=tuple(value.split("/"))
    if any(not p or p in (".","..") or p.endswith((" ",".")) or _RESERVED.match(p) for p in parts):
        raise Denied("Traversal, reserved or ambiguous path component.")
    return parts

