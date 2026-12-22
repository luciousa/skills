-- OPTIONAL DERIVED PROJECTION; NOT CANONICAL. Deferred to v1.1; extracted from approved master.
PRAGMA foreign_keys = ON;

CREATE TABLE schema_meta (
  version INTEGER PRIMARY KEY,
  applied_at TEXT NOT NULL,
  canonical_sequence INTEGER NOT NULL CHECK(canonical_sequence >= 0)
);

CREATE TABLE project (
  project_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  root_fingerprint TEXT NOT NULL,
  policy_digest TEXT NOT NULL,
  profile_digest TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE task (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  title TEXT NOT NULL,
  mode TEXT NOT NULL CHECK(mode IN
    ('DISCOVER','PLAN_ONLY','IMPLEMENT','VERIFY_ONLY','REVIEW_ONLY','HANDOFF')),
  state TEXT NOT NULL CHECK(state IN
    ('CREATED','DISCOVERY','PLANNING','AWAITING_APPROVAL','APPROVED',
     'IMPLEMENTING','VERIFYING','REVIEWING','READY_TO_COMPLETE',
     'COMPLETED','PAUSED','CANCELLED')),
  risk TEXT NOT NULL CHECK(risk IN ('R0','R1','R2','R3','R4')),
  revision INTEGER NOT NULL CHECK(revision >= 1),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id),
  FOREIGN KEY(project_id) REFERENCES project(project_id)
);

CREATE TABLE snapshot (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  snapshot_id TEXT NOT NULL,
  head_commit TEXT,
  branch TEXT,
  digest TEXT NOT NULL,
  completeness TEXT NOT NULL CHECK(completeness IN ('complete','bounded','unknown')),
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, snapshot_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE requirement (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  requirement_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  kind TEXT NOT NULL,
  statement TEXT NOT NULL,
  priority TEXT NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, requirement_id, revision),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE plan (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  plan_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  digest TEXT NOT NULL,
  scope_digest TEXT NOT NULL,
  snapshot_id TEXT NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, plan_id, revision),
  FOREIGN KEY(project_id, task_id, snapshot_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id)
);

CREATE TABLE decision (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  decision_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  status TEXT NOT NULL CHECK(status IN ('proposed','approved','rejected','superseded')),
  question TEXT NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, decision_id, revision),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE approval (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  approval_id TEXT NOT NULL,
  subject_kind TEXT NOT NULL,
  subject_digest TEXT NOT NULL,
  authority_ref TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('granted','denied','revoked')),
  issued_at TEXT NOT NULL,
  expires_at TEXT,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, approval_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE artifact (
  project_id TEXT NOT NULL,
  artifact_id TEXT NOT NULL,
  task_id TEXT,
  kind TEXT NOT NULL,
  classification TEXT NOT NULL,
  relative_ref TEXT NOT NULL,
  digest TEXT NOT NULL,
  size_bytes INTEGER NOT NULL CHECK(size_bytes >= 0),
  created_at TEXT NOT NULL,
  PRIMARY KEY(project_id, artifact_id),
  FOREIGN KEY(project_id) REFERENCES project(project_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE evidence (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  evidence_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  snapshot_id TEXT,
  digest TEXT NOT NULL,
  validity TEXT NOT NULL CHECK(validity IN ('valid','stale','unknown','invalid')),
  observed_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  artifact_id TEXT,
  PRIMARY KEY(project_id, task_id, evidence_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, snapshot_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id),
  FOREIGN KEY(project_id, artifact_id) REFERENCES artifact(project_id, artifact_id)
);

CREATE TABLE changeset (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  changeset_id TEXT NOT NULL,
  baseline_id TEXT NOT NULL,
  diff_digest TEXT NOT NULL,
  scope_status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, changeset_id),
  FOREIGN KEY(project_id, task_id, baseline_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id)
);

CREATE TABLE verification_run (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  run_id TEXT NOT NULL,
  command_id TEXT NOT NULL,
  plan_digest TEXT NOT NULL,
  snapshot_id TEXT,
  execution_status TEXT NOT NULL,
  check_outcome TEXT NOT NULL CHECK(check_outcome IN
    ('pass','fail','skipped','not_run','unknown')),
  process_exit_code INTEGER,
  started_at TEXT NOT NULL,
  ended_at TEXT,
  evidence_id TEXT,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, run_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, snapshot_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id),
  FOREIGN KEY(project_id, task_id, evidence_id)
    REFERENCES evidence(project_id, task_id, evidence_id)
);

CREATE TABLE review (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  review_id TEXT NOT NULL,
  reviewer_kind TEXT NOT NULL,
  disposition TEXT NOT NULL,
  changeset_id TEXT,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, review_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, changeset_id)
    REFERENCES changeset(project_id, task_id, changeset_id)
);

CREATE TABLE finding (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  finding_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  review_id TEXT,
  severity TEXT NOT NULL CHECK(severity IN ('blocker','high','medium','low','info')),
  status TEXT NOT NULL,
  summary TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, finding_id, revision),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, review_id)
    REFERENCES review(project_id, task_id, review_id)
);

CREATE TABLE trace_link (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  trace_id TEXT NOT NULL,
  requirement_id TEXT NOT NULL,
  requirement_revision INTEGER NOT NULL,
  evidence_id TEXT,
  changeset_id TEXT,
  plan_id TEXT,
  plan_revision INTEGER,
  relation TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, trace_id),
  FOREIGN KEY(project_id, task_id, requirement_id, requirement_revision)
    REFERENCES requirement(project_id, task_id, requirement_id, revision),
  FOREIGN KEY(project_id, task_id, evidence_id)
    REFERENCES evidence(project_id, task_id, evidence_id),
  FOREIGN KEY(project_id, task_id, changeset_id)
    REFERENCES changeset(project_id, task_id, changeset_id),
  FOREIGN KEY(project_id, task_id, plan_id, plan_revision)
    REFERENCES plan(project_id, task_id, plan_id, revision),
  CHECK ((plan_id IS NULL AND plan_revision IS NULL) OR
         (plan_id IS NOT NULL AND plan_revision IS NOT NULL))
);

CREATE TABLE checkpoint (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  checkpoint_id TEXT NOT NULL,
  task_revision INTEGER NOT NULL,
  snapshot_id TEXT,
  manifest_digest TEXT NOT NULL,
  ledger_sequence INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, checkpoint_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, snapshot_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id)
);

CREATE TABLE memory_item (
  project_id TEXT NOT NULL,
  memory_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  task_id TEXT,
  kind TEXT NOT NULL,
  topic TEXT NOT NULL,
  classification TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN
    ('proposed','verified','approved','stale','tombstoned')),
  created_at TEXT NOT NULL,
  expires_at TEXT,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, memory_id, revision),
  FOREIGN KEY(project_id) REFERENCES project(project_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE event (
  project_id TEXT NOT NULL,
  sequence INTEGER NOT NULL CHECK(sequence >= 1),
  event_id TEXT NOT NULL,
  task_id TEXT,
  event_type TEXT NOT NULL,
  correlation_id TEXT NOT NULL,
  actor_kind TEXT NOT NULL,
  occurred_at TEXT NOT NULL,
  prev_digest TEXT,
  digest TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, sequence),
  UNIQUE(project_id, event_id),
  FOREIGN KEY(project_id) REFERENCES project(project_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE INDEX ix_task_state ON task(project_id, state, updated_at);
CREATE INDEX ix_evidence_validity ON evidence(project_id, task_id, validity);
CREATE INDEX ix_run_check ON verification_run(project_id, task_id, command_id, started_at);
CREATE INDEX ix_memory_topic ON memory_item(project_id, topic, status);
CREATE INDEX ix_event_corr ON event(project_id, correlation_id);
CREATE INDEX ix_trace_req ON trace_link(project_id, task_id, requirement_id);
CREATE INDEX ix_approval_subject ON approval(project_id, task_id, subject_digest);
