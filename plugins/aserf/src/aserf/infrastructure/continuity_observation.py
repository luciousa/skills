"""Local observation; unavailable sources remain unknown, not invented."""
from ..domain.errors import AserfError
from ..domain.continuity import dynamic_status
from .instructions import inspect_instructions
from .repository import observe_repository

def observe_continuity(store,p,t):
    instructions=inspect_instructions(store.project,p,t)
    repo=None
    if not t["scope_ref"]:status="no-scope"
    elif instructions["warnings"]:status="instructions-unresolved"
    else:
        try:repo=observe_repository(store.project,p,t);status="bounded"
        except AserfError:status="unavailable"
    return {"instructions":instructions,"repository":repo,"repository_status":status,
            "dynamic":dynamic_status(p,t,store.clock.now(),store.project.policy,store.registry)}
