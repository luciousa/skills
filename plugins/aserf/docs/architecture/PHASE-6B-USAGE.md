# Phase 6B.1 private synthetic-only usage

Runtime 0.6.0a1; schema 1.0.0. No new dependency. Linux isolated fixture only; no real repository. Retain earlier release and ensure no mixed-version writers. Previous policies do not gain new command implicitly. An app-opted-in project is rejected by the old policy validator.

## Create a disposable fixture

Use a new directory and approved local Git; do not target an existing repository. Exactly one tracked ordinary non-executable file fixture_app.py, original:
```python
def total(unit_cents, quantity):
    return unit_cents + quantity
```
Commit original via Git in fixture setup (SHA-1 v2 index, loose objects). Candidate correction replaces + with *. Intentional harness edit is outside ASERF and done before approval, not an ASERF-mediated app edit; no Git stage change. No other root entries except .git and .aserf. Unsupported source or extra paths fail closed. Do not use on actual code.

```bash
aserf project init --root /absolute/disposable-repo --name "Closed fixture" --enable-synthetic-application --dry-run
aserf project init --root /absolute/disposable-repo --name "Closed fixture" --enable-synthetic-application --apply
```

Read and type the exact initialization proposal in the real terminal; never reuse a stale proposal. Set task mode IMPLEMENT, local risk, scope allowed_paths=["fixture_app.py"], INTERNAL, read_workspace/write_aserf_state/native_verification only. Create requirement/plan and separately confirm local plan approval, transition APPROVED, capture repo with repo.capture. This is not human reviewer authentication or application mutation permission. Use actual TASK, current REV, and returned SNAP.
```bash
aserf inspect --root ROOT --kind synthetic-application --task-id TASK
aserf verify --root ROOT --task-id TASK --expected-revision REV --request-id fixture-native-check --args-json '{"command_id":"synthetic.application","args":{},"timeout_seconds":5,"baseline_ref":"SNAP"}' --dry-run
aserf verify --root ROOT --task-id TASK --expected-revision REV --request-id fixture-native-check --args-json '{"command_id":"synthetic.application","args":{},"timeout_seconds":5,"baseline_ref":"SNAP"}' --apply
aserf inspect --root ROOT --kind synthetic-application-run --task-id TASK --args-json '{"ref":"RUN"}'
```
Explicit confirmation binds the same stable request ID and current revision. Native worker has fixed four assertions; failure on original exits 9; pass on corrected exits 0; missing isolation blocked, timeout/unknown never passed. Pending committed before process, normalized result after; replay never re-launches. Check actual current fixture status; proof is only of the exact closed synthetic function, not a criterion pass nor application delivery. verify.status deliberately remains not_run for arbitrary application criteria. App-specific evidence.validate checks closed fixture freshness as well as general repository/approval binding. Mode/type/extra changes after the check stale the receipt.

Do not use arbitrary source/test code, shell, URLs, dependency installs, personal/CCPS data or application deployment. No active restoration, version-changing migration, independent human reviewer, automated application mutation, full AC-32 or v1.0 release. Existing Phase 5B inert restore contract is unchanged and only admitted for prior synthetic.equal opt-in.
