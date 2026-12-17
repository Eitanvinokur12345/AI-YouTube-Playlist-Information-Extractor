# Evidence workbench

This workbench indexes the complete frozen corpus without treating indexing as analysis.
The existing website and EXCAVA plugin are preserved. Future user-configurable AI is not
declared complete by this archive tooling.

## Rebuild and search

Python 3.11+, SQLite FTS5 and Git are sufficient. No dependencies or API keys are needed.

```sh
git fetch --depth=1 origin 2ce91d7becac95063a9842fd01cf0998b1ae16ea
python -m src.research_core build
python -m src.research_core status
python -m src.research_core search '"frontend"'
python -m src.research_core show 'skill:frontend-design'
python -m src.research_core export --out scratch/research-index
```

The database at `scratch/research.sqlite` is disposable. Every evidence row has a Git
revision, path, original locator and SHA-256 of its canonical JSON. It resolves array
offsets in the **frozen** tree, never against moving current arrays. Later video text
is pinned separately to the checkout revision. Full-text search includes source text;
`show` returns evidence, complete historical findings and publisher matches. JSONL
exports are partitioned by subject type for inexpensive selective machine access.

## Review queues

`review_transcript`, `review_fragment`, `acquire_video_evidence`, `review_stored_record`,
`resolve_publisher`, `retrieve_primary_source`, `review_source_configuration` and
`unresolved_locator` identify the next needed work. `legacy_finding` means a prior
ledger finding exists, not that publisher readiness or safety was established.

```sh
python -m src.research_core claim --queue review_transcript --count 20 --owner analyst --out scratch/assigned.json
python -m src.research_core validate scratch/findings.json
```

SQLite transactions and expiring leases prevent overlapping analyst assignments.
Rebuilding the disposable database resets leases; do not rebuild during active claims.
The validation gate rejects wrong revisions, missing exact quotes, changed evidence,
duplicate IDs, completed IDs and video credit based on descriptions or fragments.
It does **not** prove semantic correctness. An analyst must inspect each candidate.
Commit reviewed findings to `batches/`; keep insufficient-source cases in `exceptions/`.

## Measured archive analysis

`src.research_worker` uses the existing Groq credential in the repository runtime.
Its bounded run saves candidates, rejected outputs and token usage as a workflow
artifact. A candidate earns no published completion, source-readiness or malware
clearance credit. It stops on authentication, permission or quota errors. It does not
rotate credentials to continue a rate-limited request. Inputs are public repository
records; no local private files or credentials are sent as model content.

The supported JSON response format follows [Groq's documentation](https://console.groq.com/docs/structured-outputs).
Schema/quote checking is a grounding check, not a substitute for semantic review.

## Video evidence and security

New direct-video runs retain full structured responses in `data/research_evidence/videos/`
before merging extracted records. Each receipt records the model, prompt hash, output
hash and usage, including irrelevant-video decisions. Observation timestamps, coverage
limitations and demonstrated input/output pairs are requested from the model. They
remain **unreviewed model observations**, not independent visual verification.

`python -m src.source_audit` retrieves the exact pinned raw files listed in
`docs/source-ready.json`, verifies their SHA-256, compares them to the same files inside
the publisher archive, and inventories regular package files. It never runs downloaded
code. Static indicators are investigation leads. Size limits, unsupported entries,
symlinks, dependencies, submodules and LFS limitations are explicit. Antivirus results
must identify the actual engine, signature version and scanned bytes separately.

## Examples

Examples must distinguish `proposed_unexecuted`, `executed_local_demo`, and
`publisher_demonstration`. Preserve the exact source prompt separately from an adapted
example. A useful example includes target tool, inputs, output artifact, acceptance test,
source identity and scan scope. An attractive screenshot does not verify a skill.
