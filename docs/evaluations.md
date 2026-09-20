# Skill evaluations

## Evaluation contract

Each skill keeps its evaluation definition at `skills/<name>/evals/evals.json`. An entry has a stable numeric `id`, a user-facing `prompt`, an `expected_output`, and one or more relative fixture paths. The current packages each define three evaluations:

| Package | Scenarios |
| --- | --- |
| `technical-documentation` | Fresh service documentation, selective stale-doc maintenance, and conservative sparse-evidence documentation. |
| `contextual-help-documentation` | Fresh contextual Help, incremental Help maintenance, and permission-gated/incomplete evidence. |

Fixtures are intentionally small. They may contain application code, tests, existing docs, Help content, or manifests only where those files are evidence for the requested behavior. Do not add a real product, secrets, caches, or generated evaluator output to a fixture.

## Run and review

Copy a fixture to an isolated work directory before asking an agent to complete its paired prompt. Keep the prompt and fixture identical when comparing a run with a skill to one without it. Run fixture tests from the copied fixture when present:

```powershell
Set-Location skills/contextual-help-documentation/evals/files/fresh-project-workspace
python -m pytest -q
```

Then inspect the delivered files. Compare factual claims to the fixture implementation, preserve valid existing material for incremental cases, check that required uncertainty is explicit, and confirm the relevant boundary was honored. For contextual Help, also review inventory coverage, manifest authority, deterministic resolution, and raw-Markdown-safe rendering if the fixture permits implementation.

`technical-documentation/evals/files/sparse-evidence` has no test module. Its absence of executable tests is itself part of the sparse-evidence scenario; review that evaluation against its source files and expected output instead of interpreting pytest's “no tests ran” exit status as a workflow failure.

## Add or change an evaluation

1. Add a compact fixture under `skills/<name>/evals/files/<fixture-name>/`.
2. Add or update the matching `evals.json` entry; do not reuse an existing ID.
3. Include only evidence needed for a reviewer to determine the expected result.
4. Add focused fixture tests if behavior needs executable evidence.
5. Update the package documentation or source specification when the scenario changes the workflow contract.

Generated runs belong in `skills/<name>-workspace/` or `skills/<name>-review/`, both ignored by Git. Do not mistake a passing fixture test for a successful evaluation: the expected documentation output requires human or evaluator review.
