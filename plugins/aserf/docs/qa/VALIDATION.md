# Design QA

Run `python scripts/validate_foundation.py` from the repository root using an approved environment with Python 3.11+ and jsonschema/referencing. No network or package installation is required by the script itself. The schema registry is local and disallows remote retrieval.

The validator checks schema meta-validity, references resolvable offline, example positive/negative shapes, required tool catalog args/success payload shapes, ID counts/uniqueness, workflow guard/edge consistency, no non-IMPLEMENT paths to IMPLEMENTING, terminal state invariants, register/catalog consistency, ADR count, approved master hash, and a canonical JSON digest golden vector. Negative fixtures represent schema rejection only, not actual security tests. Catalog restrictions, same-project refs, actual authority, time validity, digests/chain, path normalization, OS isolation, state transitions and process receipt behavior must be implemented and tested in later phases.

Do not change the validated fixture set to hide a failed requirement. Add new negative cases and record changes. Review Mermaid diagrams textually; no renderer is required and no rendered verification is claimed.
