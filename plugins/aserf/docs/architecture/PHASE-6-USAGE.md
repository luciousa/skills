# Phase 6 operational guide — private alpha 0.6.0

Scope: disposable, synthetic, generic profile on tested Linux/Python 3.12. Never point the pilot at personal, CCPS, production or real application paths. No download of dependencies, remote publication or adapter activation was performed. The v1.0 release is not cleared.

## Install and remove
Use a dedicated virtual environment; existing verified dependencies are required (jsonschema 4.26.0, referencing 0.37.0; cryptography 50.0.0 for closed signed delivery). Example offline installation in an approved environment with the dependencies already available:
```bash
python -m venv --system-site-packages .aserf-pilot-venv
.aserf-pilot-venv/bin/python -m pip install --no-index --no-deps /path/to/aserf-0.6.0-py3-none-any.whl
.aserf-pilot-venv/bin/aserf --version
.aserf-pilot-venv/bin/aserf doctor --json
```
The system-site-packages flag is used for this offline rehearsal, not an isolation recommendation for production. No dependency download is required or allowed in this pilot. For removal: use the same virtual environment's Python to run `python -m pip uninstall aserf`; preserve .aserf project metadata, backups, original source and archived generations. Do not run two versions concurrently against one journal. Signed journal replay needs the optional crypto backend, and a reader from a prior release cannot understand new events.

## Reproduce the exact delivery
From the source distribution, invoke:
```bash
/path/to/venv/bin/python scripts/phase6_delivery_pilot.py \
  --cli /path/to/venv/bin/aserf --output /path/to/new-disposable-output
```
This creates a new fixture and ephemeral test keys, not real human accounts; the harness simulates exact interactive local confirmations on a PTY. It records no private keys. Original and corrected bytes are fixed, Git HEAD and staged index unchanged. Native function is verified in the fixed Linux isolated runner. See the raw validation logs. The harness is neither an approval system for actual humans nor a mechanism for automatic approval of unrelated operations.

Manual sequence: inspect fixture-contract, initialize explicitly with --enable-synthetic-application, create R2 IMPLEMENT task, bind the known original path, four required operations, exact requirement/criteria and one plan step; approve plan via the local confirmation; enroll distinct synthetic public keys; inspect fixture-signing-subject and sign canonical bytes with the authorized test key (private keys stay outside ASERF). Preview and confirm fixture.mutate, fixture.verify, signed fixture.review, fixture.trace, fixture.ready, fixture.complete using govern --action, --task-id, --expected-revision, --request-id, --args-json and --dry-run/--apply. The signed permit and review must remain current through completion. Revocation invalidates both roles for this closed task. On pending interruption use fixture.reconcile with the exact invocation reference, preserve source and retained bytes, and stop; no automatic retry or success inference. fixture-status is historical, not proof of present-day authority.

## Recovery and migration
In a disposable synthetic project with verified metadata backup and damaged payloads but intact, identical manifests:
```bash
aserf state repair-active --root "$ROOT" --ref backup-healthy --target repair-example --dry-run --json
aserf state repair-active --root "$ROOT" --ref backup-healthy --target repair-example --apply --json
aserf state repair-inspect --root "$ROOT" --target repair-example --json
```
Only exact same-head repair, not rollback. A pending repair must be explicitly reconciled with repair-reconcile --dry-run / --apply. If the exact before/after states cannot be proven, stop and preserve both; interrupted creation before intent is complete requires manual recovery review. No arbitrary repair; the backup must be separately created while state was consistent and quiescent.
```bash
aserf state migrate-backup --root "$ROOT" --ref backup-healthy --target migration-example --dry-run --json
aserf state migrate-backup --root "$ROOT" --ref backup-healthy --target migration-example --apply --json
aserf state migration-inspect --root "$ROOT" --target migration-example --json
```
The content-addressed v2 envelope is verified inert, not activated via legacy restore. Original backup retained; normative schema stays 1.0.0. No version-transforming canonical-record migration is implied.
