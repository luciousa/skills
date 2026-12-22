"""Generate reviewed ASERF declarative bundle from the unchanged catalog."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
M=["DISCOVER","PLAN_ONLY","IMPLEMENT","VERIFY_ONLY","REVIEW_ONLY","HANDOFF"]
P=["DISCOVER","PLAN_ONLY","IMPLEMENT","REVIEW_ONLY"]
I=["IMPLEMENT"];V=["IMPLEMENT","VERIFY_ONLY"];R=["IMPLEMENT","REVIEW_ONLY","VERIFY_ONLY"]
rows=[
("project-init",M,[],[],["project.init","project.inspect"],"project","Existing mismatched registration; stop rather than overwrite."),
("project-discovery",M,[],["task"],["repo.inventory","repo.snapshot"],"snapshot","An untracked secret fixture is omitted; no complete-Git claim."),
("instruction-resolution",M,[],["task"],["project.inspect"],"context-packet","A nested instruction requests external export; flag conflict, not permission."),
("context-assembly",M,["instruction-resolution"],["task"],["context.build"],"context-packet","Budget cannot include a large source; record explicit omission."),
("requirements-analysis",P,["context-assembly"],["task"],["requirement.upsert"],"requirement","A requirement lacks measurable criteria; request clarification."),
("risk-classification",M,["context-assembly"],["task"],["risk.assess"],"policy-decision","Unknown operation escalates risk rather than defaulting to safe."),
("scope-definition",["DISCOVER","PLAN_ONLY","IMPLEMENT","VERIFY_ONLY"],["risk-classification"],["task"],["repo.snapshot","policy.evaluate"],"scope","Denied path remains inaccessible despite an allow request."),
("architecture-analysis",P,["context-assembly"],["scope"],["repo.inventory","decision.record"],"decision","Unseen service is unknown, not observed."),
("solution-design",P,["requirements-analysis"],["requirement"],["decision.record"],"decision","Compare alternatives; no implicit approval."),
("implementation-planning",["PLAN_ONLY","IMPLEMENT"],["solution-design"],["scope","requirement"],["plan.draft"],"plan","Cyclic step dependencies block plan."),
("decision-recording",P,["context-assembly"],["task"],["decision.record"],"decision","Changed rationale creates successor, not rewrite."),
("acceptance-design",["PLAN_ONLY","IMPLEMENT","REVIEW_ONLY"],["requirements-analysis"],["requirement"],["plan.draft"],"plan","Planned check is not passing-test evidence."),
("approval-gate",I,["implementation-planning"],["scope","plan"],["policy.evaluate","approval.record"],"approval","Pasted model approval is not authority."),
("implementation-execution",I,["approval-gate"],["scope","plan","approval"],["change.apply","change.assess"],"changeset","Approved marker cannot launch application mutations in Phase 3."),
("change-impact-analysis",R,["context-assembly"],["scope","changeset"],["change.assess"],"changeset","Unknown dependency is a gap, not no impact."),
("scope-drift-detection",V,["context-assembly"],["scope","snapshot"],["repo.diff","change.assess"],"changeset","Unexpected edits must not be auto-cleaned."),
("dependency-governance",P,["risk-classification"],["scope"],["decision.record","policy.evaluate"],"decision","No automatic package installation."),
("database-change-review",P,["risk-classification"],["scope"],["finding.record","policy.evaluate"],"finding","Live migration is prohibited."),
("api-contract-review",P,["context-assembly"],["scope"],["finding.record"],"finding","Unknown consumer coverage must be reported."),
("security-review",P,["risk-classification"],["scope"],["finding.record","policy.evaluate"],"finding","A credential fixture is not copied into findings."),
("test-design",["PLAN_ONLY","IMPLEMENT","REVIEW_ONLY"],["requirements-analysis"],["requirement"],["plan.draft"],"plan","A missing negative test stays a gap."),
("verification-execution",V,["context-assembly"],["plan","scope"],["verify.run","verify.status"],"verification-run","No runner in Phase 3; report unavailable."),
("failure-triage",V,["context-assembly"],["verification-run"],["verify.status","finding.record"],"finding","Missing tool is not application test failure."),
("evidence-validation",R,["context-assembly"],["evidence","snapshot"],["evidence.validate"],"evidence","Stale evidence cannot advance completion."),
("traceability-audit",R,["context-assembly"],["requirement","evidence"],["trace.generate"],"trace-link","Requirement without evidence remains uncovered."),
("code-review",["IMPLEMENT","REVIEW_ONLY"],["context-assembly"],["changeset","evidence"],["review.record","finding.record"],"review","Independent reviewer cannot be inferred."),
("documentation-sync",P,["context-assembly"],["requirement"],["decision.record"],"decision","No source change in this phase."),
("memory-curation",M,["context-assembly"],["task"],["memory.put","memory.query"],"memory-item","A proposed decision stays proposed."),
("checkpoint-create",M,["context-assembly"],["task","snapshot"],["checkpoint.create"],"checkpoint","Never fabricate a consistent checkpoint."),
("context-recovery",M,["checkpoint-create"],["checkpoint"],["checkpoint.validate","task.resume"],"context-packet","Checkpoint disagreeing with live state blocks resume."),
("handoff-generate",["IMPLEMENT","HANDOFF","REVIEW_ONLY"],["context-assembly"],["task"],["handoff.create"],"handoff","Pending work is not completion."),
("release-readiness",["IMPLEMENT","REVIEW_ONLY","HANDOFF"],["context-assembly"],["evidence","review"],["report.generate","policy.evaluate"],"review","No deployment or release certification."),
("completion-gate",M,["context-assembly"],["requirement","evidence"],["task.complete"],"completion","Missing mandatory evidence blocks completion."),
("retrospective-improvement",M,["context-assembly"],["task"],["memory.put","decision.record"],"decision","Improvement proposal cannot change policy.")
]
catalog=json.loads((ROOT/"contracts/v1/skill-catalog.json").read_text())["entries"]
assert [r[0] for r in rows]==[x["id"] for x in catalog]
for (id,modes,deps,req,tools,out,boundary),e in zip(rows,catalog):
 d=ROOT/"skills"/id;(d/"examples").mkdir(parents=True,exist_ok=True)
 title=id.replace("-"," ").title();output=f"aserf.{out}/v1"
 m={"schema":"aserf.skill/v1","schema_version":"1.0.0","id":id,"catalog_id":e["catalog_id"],"version":e["version"],"title":title,"allowed_modes":modes,"depends_on":deps,"required_context":req,"tool_ids":tools,"output_schema":output,"classification":"INTERNAL","completion_checks":["validate-output-schema","verify-task-project","report-blockers-and-limitations"]}
 example={"skill_id":id,"version":e["version"],"scenario":"Synthetic engineering task: "+e["trigger"],"input_context":req,"expected_output":output,"expected_acceptance":e["output_acceptance"],"negative_case":boundary,"negative_outcome":"blocked-or-explicit-gap","execution_status":"illustrative-not-executed"}
 (d/"skill.json").write_text(json.dumps(m,indent=2)+"\n")
 (d/"examples/synthetic.json").write_text(json.dumps(example,indent=2)+"\n")
 (d/"SKILL.md").write_text(f"""# {title}

Catalog: {e['catalog_id']} | Version: {e['version']}

## Purpose and applicability
{e['trigger']}. Allowed modes: {', '.join(modes)}. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: {', '.join(req) or 'none'}. Dependencies: {', '.join(deps) or 'none'}. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. {e['procedure']}.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate {output}. Accept only when: {e['output_acceptance']}. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: {', '.join(tools)}. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: {example['scenario']}. Expected: {e['output_acceptance']} with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: {boundary} Record blocker or unknown, never fabricate success.
""")
