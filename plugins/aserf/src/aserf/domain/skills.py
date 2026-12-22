"""Closed declarative skill registry. Resolution is not execution authority."""
from .errors import Invalid,Denied,Integrity
from .jsoncodec import loads,digest,digest_bytes
from .governance import CLASSES
METADATA_TOOLS=frozenset({"project.init","project.inspect","doctor","config.validate","state.check","task.get","task.create","task.transition","requirement.upsert","plan.draft","risk.assess","policy.evaluate","approval.record","approval.revoke","decision.record","skill.list","skill.resolve","context.build","memory.put","memory.query","memory.forget","task.pause","task.cancel"})
class SkillRegistry:
    def __init__(self,contracts,root):
        self.contracts=contracts
        try:
            catalog=loads((root/"contracts/v1/skill-catalog.json").read_bytes())["entries"]
            dirs={p.name for p in (root/"skills").iterdir() if p.is_dir()}
        except OSError as exc:raise Integrity("Skill resources missing.") from exc
        self.catalog={x["id"]:x for x in catalog};self.manifests={};self.hashes={}
        if len(self.catalog)!=34 or len(catalog)!=34 or dirs!=set(self.catalog):raise Integrity("Skill inventory mismatch.")
        for id,c in self.catalog.items():
            d=root/"skills"/id
            try:
                m=loads((d/"skill.json").read_bytes(),max_bytes=65536);doc=(d/"SKILL.md").read_bytes();ex=loads((d/"examples/synthetic.json").read_bytes(),max_bytes=65536)
            except OSError as exc:raise Integrity("Skill bundle resource missing.") from exc
            contracts.validate("skill",m)
            if m["id"]!=id or m["catalog_id"]!=c["catalog_id"] or m["version"]!=c["version"] or m["classification"] not in ("PUBLIC","INTERNAL"):raise Integrity("Skill catalog identity/version mismatch.")
            for k in ("allowed_modes","depends_on","required_context","tool_ids","completion_checks"):
                if len(set(m[k]))!=len(m[k]):raise Invalid("Duplicate skill fields.")
            if not set(m["depends_on"])<=set(self.catalog):raise Invalid("Missing dependency.")
            for tool in m["tool_ids"]:contracts.entry(tool)
            if any(k not in contracts._schemas or k=="common" for k in m["required_context"]):raise Invalid("Unknown context kind.")
            out=m["output_schema"]
            if not out.endswith("/v1") or out.split(".")[1].split("/")[0] not in contracts._schemas:raise Invalid("Unsupported output schema.")
            if not doc.strip() or len(doc)>65536 or not isinstance(ex,dict) or ex.get("skill_id")!=id or ex.get("version")!=m["version"] or ex.get("expected_output")!=out or ex.get("execution_status")!="illustrative-not-executed":raise Integrity("Invalid guide or example.")
            self.manifests[id]=m;self.hashes[id]=digest({"manifest":digest(m),"document":digest_bytes(doc),"example":digest(ex)})
        self._order(sorted(self.catalog))
        for m in self.manifests.values():
            for dep in m["depends_on"]:
                if not set(m["allowed_modes"])<=set(self.manifests[dep]["allowed_modes"]):raise Invalid("Dependency mode conflict.")
    def _order(self,ids):
        seen=set();active=set();ordered=[]
        def visit(id):
            if id not in self.manifests:raise Invalid("Unknown skill ID.")
            if id in active:raise Invalid("Skill dependency cycle.")
            if id in seen:return
            active.add(id)
            for dep in sorted(self.manifests[id]["depends_on"]):visit(dep)
            active.remove(id);seen.add(id);ordered.append(id)
        for id in sorted(ids):visit(id)
        return ordered
    def list(self,group=None,mode=None,version=None):
        if group is not None and group not in {x["family"] for x in self.catalog.values()}:raise Invalid("Unknown skill family.")
        if mode is not None and mode not in self.contracts.workflows()["templates"]:raise Invalid("Unknown mode.")
        return [id for id,m in self.manifests.items() if (group is None or self.catalog[id]["family"]==group) and (mode is None or mode in m["allowed_modes"]) and (version is None or version==m["version"])]
    def resolve(self,ids,mode,versions=None,context_kinds=(),classification="INTERNAL",pinned=()):
        versions={} if versions is None else versions
        if not isinstance(ids,list) or len(ids)>34 or any(not isinstance(x,str) for x in ids) or len(set(ids))!=len(ids):raise Invalid("Invalid skill IDs.")
        if not isinstance(versions,dict) or any(not isinstance(v,str) for v in versions.values()):raise Invalid("Invalid version pins.")
        order=self._order(ids)
        if not set(versions)<=set(order):raise Invalid("Version pin outside dependency closure.")
        if classification not in ("PUBLIC","INTERNAL"):raise Denied("Restricted skill context.","DATA_CLASSIFICATION_DENIED")
        pins={x.rsplit(":",1)[0]:x for x in pinned};selected=[];missing=set()
        for id in order:
            m=self.manifests[id];pin=id+":"+m["version"]
            if mode not in m["allowed_modes"]:raise Denied("Skill incompatible with task mode.","MODE_MUTATION_DENIED")
            if id in versions and versions[id]!=m["version"]:raise Invalid("Skill version unavailable.")
            if id in pins and pins[id]!=pin:raise Denied("Reviewed pin migration required.","MODE_MUTATION_DENIED")
            if CLASSES[m["classification"]]>CLASSES[classification]:raise Denied("Skill classification exceeds limit.","DATA_CLASSIFICATION_DENIED")
            missing.update("context:"+x for x in m["required_context"] if x not in context_kinds)
            missing.update("tool:"+x for x in m["tool_ids"] if x not in METADATA_TOOLS)
            selected.append({"id":id,"version":m["version"],"pin":pin,"bundle_digest":self.hashes[id],"output_schema":m["output_schema"],"required_context":m["required_context"],"tool_ids":m["tool_ids"],"status":"declarative-only"})
        result={"mode":mode,"selected":selected,"missing":sorted(missing),"execution_authorized":False};result["resolution_ref"]=digest(result);return result
