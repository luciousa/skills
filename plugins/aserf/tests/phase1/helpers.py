from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from aserf.application.project import ProjectInitializer, LocalInitConsent

class FrozenClock:
    def now(self):return "2026-12-20T18:30:00Z"

def initialize(root, registry, name="Synthetic Project"):
    i=ProjectInitializer(registry,FrozenClock())
    p=i.preview(root,name,["generic"])
    return i.initialize(root,name,["generic"],LocalInitConsent(p.proposal_digest,True))

def draft(project, *, rid=None, tid=None, revision=1):
    now=FrozenClock().now()
    return {"schema":"aserf.task/v1","schema_version":"1.0.0","project_id":project.project_id,
            "record_id":rid or "draft-"+uuid4().hex,"revision":revision,"created_at":now,
            "actor":{"kind":"system","ref":"synthetic-fixture"},"task_id":tid or str(uuid4()),
            "title":"Synthetic draft","intent":"Exercise storage only; no application changes.",
            "mode":"PLAN_ONLY","risk":"R1","state":"CREATED","scope_ref":None,"plan_ref":None,"updated_at":now}
