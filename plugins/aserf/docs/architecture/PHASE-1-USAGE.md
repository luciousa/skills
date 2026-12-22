# Phase 1 local usage and implementation boundaries

## Installation and verification

Source mode uses PYTHONPATH=src. Wheel mode requires already installed approved jsonschema and referencing packages as pinned metadata; dependency inventory identifies Linux test versions. From approved local files only, build: `python -m pip wheel --no-index --no-deps --no-build-isolation --no-cache-dir --wheel-dir ./dist .`. Install a wheel in a selected local environment: `python -m pip install --no-index --no-deps path/to/aserf-0.1.0-py3-none-any.whl`. Do not attempt dependency fetch or publication without approval. Test source checkout: `python -m unittest discover -s tests/phase1 -v` with PYTHONPATH=src.

Supported/verified here: Linux, Python 3.12.16, available local filesystem, synthetic data. Windows/macOS and Python 3.11/other versions targets unverified. Native scripts/SDKs/hosts not probed.

## CLI reference

| CLI | Operation | Side effect |
|---|---|---|
| aserf doctor [--root ROOT] [--profile NAME] [--adapter NAME] --json | Local capability/schema registry check, optional explicit registered root/committed state | No writes/probes |
| aserf project init --root ROOT --name NAME [--profile NAME] --dry-run --json | Stable plan/paths, conflict and root checks; default if no apply | None |
| aserf project init --root ROOT --name NAME [--profile NAME] --apply --json | Interactive exact proposal confirmation | New .aserf metadata only; no overwrite |
| aserf project inspect --root ROOT --json | Verify identity, configuration and marker | Read-only |
| aserf config validate --root ROOT --json | Registered config/policy validation | Read-only |
| aserf state check --root ROOT [--max-records N] --json | Verify committed chain and pending/lock indications | Read-only; no repair |
| aserf request [--root ROOT] | Strict JSON tool-request envelope from stdin, one JSON result | Read-only; apply denied |
| aserf --help / --version | CLI documentation/development version | None |

All future tool IDs are cataloged/design-only; runtime dispatch returns unavailable after validation. A local terminal confirmation demonstrates limited local-session consent only; it is not enterprise authority or an unforgeable user-presence proof. Raw JSON `dry_run:false` cannot initialize. A `--apply` command from a noninteractive process fails closed. Inspect planned paths before approving; do not use root, network share, consumer production repository or symlink alias as initial fixtures.

Preview config_digest is the proposed configuration/policy digest (warning emitted, stable before time of creation); existing initialization and applied result use actual config digest. Read-only report refs are transient digests, not evidence artifacts. JSON machine mode outputs one envelope on stdout; prompts/errors go to stderr as appropriate. Argument errors do not echo raw inputs. `state check` nonzero on integrity/pending/lock/incomplete scan, unknown counts are not reported as zero.

## State layout

```text
<explicit-project>/
  .aserf/
    .gitignore             # runtime and local metadata ignored by default
    project.json           # root-bound ID, conservative configuration
    policy.json            # baseline policy, no active command catalog
    initialized.json       # bootstrap consent receipt and integrity binding
    runtime/
      write.lock           # only while a writer is active, or abandoned after failure
      staging/<uuid>/       # uncommitted transactions, ignored by committed readers
      commits/00000001-<uuid>/
        manifest.json
        draft.json
        event.json
        idempotency.json
```

No runtime task authoring CLI in Phase 1. The internal draft storage primitive exists to prove transactions and revisions with synthetic fixtures. It validates inert task drafts only and does not establish permission or actual implementation status.

## Recovery and limitations

- A failed/incomplete root bootstrap leaves .aserf without a valid receipt. Do not overwrite; preserve and review data with the owner.
- A killed process can leave an uncommitted staging directory and write.lock. Committed records remain readable through verified internal read; state check indicates blocked operational readiness. **No automatic lock stealing, stage deletion, cleanup, repair, or destructive rollback.** Before any manual recovery, preserve a safe authorized backup, establish that no writer remains using approved OS tools and verify the committed chain. Obtain explicit owner approval for a reviewed recovery procedure. Phase 1 does not provide recovery mutation commands.
- After publication failure, a retry of the exact request digest only resolves to original receipt if committed integrity and lock status allow. A new request is not a safe retry for an ambiguous action.
- Directory sync is implemented on POSIX; Windows directory durability and junction behavior need real platform testing. No absolute assurance of power-loss durability, non-cooperating writer safety, arbitrary malicious filesystem mutations, or network mount detection. Use trusted local filesystem, separate OS controls and explicitly approved roots.
- Local digest chain detects many accidental edits; not a signature, tamper-proof ledger or enterprise audit service.
- Runtime data classification/context/policy enforcement beyond Phase 1 baseline restriction is later work. Do not store real restricted or regulated data in the internal draft writer. Only synthetic data tested.
