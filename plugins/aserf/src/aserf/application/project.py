"""Project onboarding. Human confirmation is local-session consent, not enterprise authority."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID, uuid5
import os
from typing import Any
from ..domain.errors import Invalid, Denied, Conflict, Integrity, ApprovalRequired, Unavailable
from ..domain.jsoncodec import canonical_bytes, loads, digest, subject_digest
from ..infrastructure.filesystem import PathGuard, sync_dir
from ..infrastructure.resources import ContractRegistry
from ..ports.clock import Clock, SystemClock

CONFIG=".aserf/project.json"
POLICY=".aserf/policy.json"
MARKER=".aserf/initialized.json"
IGNORE=".aserf/.gitignore"
IGNORE_BYTES=b"# ASERF private project metadata and runtime; do not commit by default.\n/runtime/\n/initialized.json\n/project.json\n/policy.json\n"
RUNTIME=".aserf/runtime"
NAMESPACE=UUID("c5bb4022-1b6e-4ac7-9ccf-8a2a27df6941")
BASE_DENIES=[".env",".env.*","**/secrets/**","**/appsettings.Production.json"]
def baseline_policy(project_id: str) -> dict[str,Any]:
    return {"schema":"aserf.policy/v1","schema_version":"1.0.0","policy_id":"policy-"+project_id,
            "revision":1,"network_default":"deny","external_telemetry":False,
            "operation_defaults":{"read_workspace":"allow_scoped","write_aserf_state":"allow_scoped",
              "native_verification":"approval_and_catalog","mutate_application":"approval_and_scope",
              "deploy":"deny","live_database":"deny","external_export":"deny"},
            "denied_paths":BASE_DENIES.copy(),"allowed_command_ids":[],"approval_required_risks":["R2","R3"],
            "blocked_risks":["R4"],"organization_policy_digest":None,
            "retention_days":{"task_receipts":180,"checkpoints":90,"raw_logs":0,"context_packets":7},
            "max_approval_hours":24}

def validate_policy(registry: ContractRegistry, policy: dict[str,Any]) -> None:
    registry.validate("policy",policy)
    if (not set(BASE_DENIES)<=set(policy["denied_paths"]) or policy["allowed_command_ids"] not in ([],["synthetic.equal"],["synthetic.application"]) or
            policy["organization_policy_digest"] is not None or policy["retention_days"]["raw_logs"]!=0):
        raise Unavailable("Policy exceeds Phase 1 safe baseline.")

def project_id_for(guard: PathGuard) -> str:
    return str(uuid5(NAMESPACE,guard.fingerprint))

def proposal_digest(config: dict[str,Any],policy: dict[str,Any]) -> str:
    return digest({"domain":"aserf.init-proposal/v1","config_without_created_at":{k:v for k,v in config.items() if k!="created_at"},"policy":policy})

def bootstrap_receipt(config: dict[str,Any],policy: dict[str,Any]) -> dict[str,Any]:
    marker={"schema":"aserf.bootstrap-marker/v1","record_id":"init-"+config["project_id"],
            "project_id":config["project_id"],"root_fingerprint":config["root_fingerprint"],
            "config_digest":digest(config),"policy_digest":digest(policy),"proposal_digest":proposal_digest(config,policy),
            "created_at":config["created_at"],"actor":{"kind":"human-local","ref":"local-session"},
            "authority_scope":"local-session-consent-only"}
    marker["digest"]=subject_digest(marker,"digest")
    return marker

@dataclass(frozen=True, slots=True)
class Preview:
    project_id: str
    proposal_digest: str
    existing: bool
    planned_paths: tuple[str,...]
    config_digest: str | None

@dataclass(frozen=True, slots=True)
class LocalInitConsent:
    """Local session confirmation; not a security token and not organization authorization."""
    proposal_digest: str
    confirmed: bool

@dataclass(frozen=True, slots=True)
class Project:
    guard: PathGuard
    _configuration: bytes
    _policy: bytes
    @property
    def config(self) -> dict[str,Any]: return loads(self._configuration)
    @property
    def policy(self) -> dict[str,Any]: return loads(self._policy)
    @property
    def project_id(self) -> str: return self.config["project_id"]
    @property
    def config_digest(self) -> str: return digest(self.config)
    @property
    def policy_digest(self) -> str: return digest(self.policy)

    def revalidate(self, registry: ContractRegistry) -> None:
        current=Project.open(self.guard.root,registry)
        if current.project_id!=self.project_id or current.config_digest!=self.config_digest:
            raise Conflict("Project configuration changed; reopen and review.")

    @classmethod
    def open(cls, root: str|Path, registry: ContractRegistry) -> Project:
        g=PathGuard(root)
        config=loads(g.read(CONFIG,max_bytes=1024*1024))
        policy=loads(g.read(POLICY,max_bytes=1024*1024))
        marker=loads(g.read(MARKER,max_bytes=4096))
        registry.validate("project",config);validate_policy(registry,policy)
        if (config["project_id"]!=project_id_for(g) or config["root_fingerprint"]!=g.fingerprint):
            raise Denied("Project identity/root mismatch.","POLICY_PROJECT_MISMATCH")
        if (config["state"]!={"kind":"filesystem","directory":RUNTIME,"sqlite_index":False}
            or config["policy_ref"]!=POLICY or config["policy_digest"]!=digest(policy)
            or policy["policy_id"]!="policy-"+config["project_id"] or not set(config["profiles"])<=registry.profiles):
            raise Integrity("Project configuration, policy or Phase 1 paths do not match.")
        if policy["allowed_command_ids"] and config["profiles"]!=["generic"]:raise Integrity("Synthetic command requires generic-only project.")
        expected=bootstrap_receipt(config,policy)
        if marker!=expected: raise Integrity("Project initialization marker is missing or inconsistent.")
        if g.read(IGNORE,max_bytes=4096)!=IGNORE_BYTES: raise Integrity("ASERF local Git ignore boundary is missing or changed.")
        for sub in (RUNTIME,RUNTIME+"/commits",RUNTIME+"/staging"):
            if not g.target(sub).is_dir(): raise Integrity("State directory unavailable.")
        return cls(g,canonical_bytes(config),canonical_bytes(policy))

class ProjectInitializer:
    def __init__(self, registry: ContractRegistry, clock: Clock|None=None):
        self.registry=registry; self.clock=clock or SystemClock()
    def _proposal(self, g: PathGuard, name: str, profiles: list[str], policy_ref: str, *, synthetic:bool=False, synthetic_application:bool=False) -> tuple[dict[str,Any],dict[str,Any]]:
        if policy_ref!=POLICY: raise Denied("Phase 1 initializes only the baseline local policy path.")
        if not isinstance(name,str) or not name.strip() or len(name)>160:
            raise Invalid("Project name must be 1–160 nonblank characters.")
        if not profiles or len(profiles)!=len(set(profiles)) or not set(profiles)<=self.registry.profiles:
            raise Invalid("Unknown, duplicate or empty profile selection.")
        pid=project_id_for(g); pol=baseline_policy(pid)
        if synthetic and synthetic_application:raise Invalid("Synthetic command opt-ins are mutually exclusive.")
        if synthetic_application:
            if profiles!=["generic"]:raise Denied("Application fixture requires generic-only profile.")
            from ..infrastructure.application_fixture import root_assessment
            root_assessment(g)
            pol["allowed_command_ids"]=["synthetic.application"]
        if synthetic:
            if profiles!=["generic"]:raise Denied("Synthetic verification opt-in requires generic-only profile.")
            pol["allowed_command_ids"]=["synthetic.equal"]
        validate_policy(self.registry,pol)
        proposal={"schema":"aserf.project/v1","schema_version":"1.0.0","project_id":pid,
                  "name":name,"root_fingerprint":g.fingerprint,"profiles":profiles.copy(),
                  "state":{"kind":"filesystem","directory":RUNTIME,"sqlite_index":False},
                  "policy_ref":POLICY,"policy_digest":digest(pol),
                  "limits":{"scan_max_files":10000,"source_max_bytes":1048576,"context_max_bytes":150000,
                    "process_output_max_bytes":1048576,"process_timeout_seconds":300,"max_parallel_processes":1},
                  "defaults":{"mode":"DISCOVER","risk":"R1"},"network":{"enabled":False},
                  "telemetry":{"external_enabled":False}}
        self.registry.validate("project",{**proposal,"created_at":self.clock.now()})
        return proposal,pol
    def preview(self, root: str|Path, name: str, profiles: list[str], policy_ref: str=POLICY, *, synthetic:bool=False, synthetic_application:bool=False) -> Preview:
        g=PathGuard(root); proposal,policy=self._proposal(g,name,profiles,policy_ref,synthetic=synthetic,synthetic_application=synthetic_application)
        pd=proposal_digest(proposal,policy)
        candidate=g.target(".aserf",must_exist=False)
        if os.path.lexists(candidate):
            try: existing=Project.open(g.root,self.registry)
            except (Integrity,Denied,Invalid) as exc:
                raise Conflict("Existing or incomplete .aserf directory; no overwrite.") from exc
            current=existing.config
            if {k:v for k,v in current.items() if k!="created_at"}!=proposal or existing.policy!=policy:
                raise Conflict("Existing ASERF configuration differs from proposed initialization.")
            return Preview(proposal["project_id"],pd,True,(),existing.config_digest)
        return Preview(proposal["project_id"],pd,False,(".aserf/",IGNORE,CONFIG,POLICY,MARKER,RUNTIME+"/commits/",RUNTIME+"/staging/"),None)
    def initialize(self, root: str|Path, name: str, profiles: list[str],
                   consent: LocalInitConsent, policy_ref: str=POLICY, *, synthetic:bool=False, synthetic_application:bool=False) -> Project:
        # This is an internal local-session operation; CLI requires a real TTY.
        p=self.preview(root,name,profiles,policy_ref,synthetic=synthetic,synthetic_application=synthetic_application)
        if consent.confirmed is not True or consent.proposal_digest!=p.proposal_digest:
            raise ApprovalRequired("Current initialization proposal requires explicit local consent.")
        if p.existing: return Project.open(root,self.registry)
        g=PathGuard(root); proposal,pol=self._proposal(g,name,profiles,policy_ref,synthetic=synthetic,synthetic_application=synthetic_application)
        new_digest=proposal_digest(proposal,pol)
        if new_digest!=consent.proposal_digest: raise Conflict("Initialization proposal changed.")
        conf={**proposal,"created_at":self.clock.now()}
        self.registry.validate("project",conf)
        # Atomically reserve .aserf. If interrupted, marker absent and later init refuses overwrite.
        g.mkdir_new(".aserf")
        g.mkdir_new(RUNTIME);g.mkdir_new(RUNTIME+"/commits");g.mkdir_new(RUNTIME+"/staging")
        g.write_new(IGNORE,IGNORE_BYTES);g.write_new(CONFIG,canonical_bytes(conf));g.write_new(POLICY,canonical_bytes(pol))
        for sub in (RUNTIME+"/commits",RUNTIME+"/staging",RUNTIME,".aserf"):
            sync_dir(g.target(sub))
        marker=bootstrap_receipt(conf,pol)
        g.write_new(MARKER,canonical_bytes(marker))
        sync_dir(g.target(".aserf"));sync_dir(g.root)
        return Project.open(root,self.registry)
