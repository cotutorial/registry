# CoTutorial Registry & Flow 0.4

Python 3.11+. Verify the ZIP digest independently before extraction. Use a clean, trusted directory with writable output/. Run from the project root.

    bash start.sh
    bash demo.sh

Default mode verifies the manifest, resolves exact references and replays previously compiled metadata into output/. Four JSON plans and four metadata-only Markdown files are produced. The synthetic demo runs only the pinned queue metrics computation. No credential, network, Docker socket or repository required. Original library Markdown contains commands for its own upstream launcher. Never pass those commands to a runner here.

## Selection

    bash start.sh select REPORT REPORT_SHA256 INPUT INPUT_SHA256 CORRELATION REVISION

Use trusted caller pins (lowercase hex), a unique correlation and the exact subject revision. Paths are local files relative to the project root or absolute. See sample/ for the two envelopes. The report digest pins the report revision. No implicit freshness or signature guarantee. Reusing an old approved pair cannot detect newer evidence. Callers must select the current pair. The report is an observation supplied by the caller, not free text or a model decision. Only these enum values select routes.json entries.

* QUEUE_ALERT requires positive hard, held or transient counts in runs. Calls the exact metrics compute function for runs only.
* PR_GAP requires atlas.pr-evidence/v1 with subject.repo, ticket, pr, base, head, tested_tree and correlation_id. Calls the fixed PR diagnosis function. Missing checks are gaps.
* READBACK_GAP and RECEIPT_GAP select inventory and tickets and request evidence. No handler dispatch.
* Unknown, incompatible or missing evidence stays HOLD. An execution flag describes one local diagnostic, never an entire flow. Advisory text has no authority.

## Composition and rebuilding

steps.registry.policy feeds Wellmanifest. projection/ contains its catalog and sidecar. steps.json binds those bytes to logical URNs, observation time (event_at null when unknown), SHA revisions and typed pass-through evidence. Runtime references are content pins, never import names. proc://cotutorial/tutorial/verify/v1 describes recipe verification only. No live operation discovery. Flows can reorder or branch using depends_on. To add a flow, create flows/NAME.json with id NAME and nodes containing exact ref, pin, depends_on and gate as in inventory.json. No Markdown or scripts to duplicate. Aliases and floating revisions fail closed. For new source bytes, update the asset hashes and revision via compose.revision, then explicitly repin affected references and routes after review.

Reproduce with trusted sibling Git checkouts at versions. The final path exposes only the upstream standalone io_contract module when uri2pact is absent. Its SHA-256 is 57c866447e89059c4c130cff00c50c94269d2a42cd7fe63d5ac1b9802999cc07.

    export PYTHONPATH="$PWD/../registry/src:$PWD/../cotutorial/src:$PWD/../uri2flow/uri2flow"
    python3 -B -m wellmanifest_registry.cli build steps.registry.policy
    bash start.sh --native --contract
    bash start.sh --native --contract --archive /absolute/path/to/Atlas-r6.107-CoTutorial-ticket-reconciliation-0.2.zip

After deliberate source edits refresh SHA256SUMS with bash manifest.sh only in a clean trusted tree before running. Review output/NAME.json before promoting it to fixtures/NAME.json and refreshing the manifest. URI2Flow strips dependencies so the unmodified export and digest remain separate from the import graph with restored edges. Contract mode uses the pinned CoTutorial adapter extraction, authority guard and DAG validator. Full import additionally requires the Rust kernel.

    (cd ../cotutorial/crates/cotutorial-kernel && cargo build --offline --release --locked)
    bash start.sh --native

Isolated offline replay with an already trusted local image:

    docker run --rm --pull=never --network none --read-only --cap-drop ALL --security-opt no-new-privileges --tmpfs /tmp --tmpfs /app/output -v "$PWD:/app:ro" -w /app python:3.12-slim bash start.sh

## Scope and evidence

sources.json records original archive name, member and archive SHA or immutable public URL. 13 byte-identical recipes, 21 projected files. Reconciliation 0.2 uses an external reconcile.py pin because its default contains an owner path. The optional archive check reads that member without extraction. Without the archive only metadata is available. The upstream 35-test selfcheck also requires expected.json, excluded from this package. No owner exports, live credentials or raw workspace. Source rights and publication require separate review.

Contract mode and offline replay passed locally. Full native metadata import passed in source-dev mode. See NATIVE.md. Docker NOT_RUN, live Subactor discovery and URT public export identity NOT_RUN. For live identity use the existing URT REGISTRY.md procedure with an independently approved export pin and as-of cutoff. Do not treat this fixture projection as operation authority or substitute the URT temporal store. Repository scanning remains cotutorial.repo_registry.build_repo_registry. Production HOLD.

* https://github.com/cotutorial/cotutorial and https://pypi.org/project/cotutorial/ (distribution availability unverified)
* https://github.com/wellmanifest/registry
* https://github.com/tellmesh/uri2flow
* https://github.com/uritime/urt/tree/main/packages/urt-artifact-graph
* https://github.com/uritime/urt/pull/51

## Local adoption

See [research and acceptance](docs/adoption.md), [observed resources](docs/baseline.json) and [pinned ticket references](adoption.json). Run bash start.sh measure to collect a local Linux baseline in stdout. The benchmark runs the offline entry point five times. Redirect outside the release tree. The ticket cards in docs/ are reference material for the four registered flows, with no private issue export or inferred issue IDs.

## 0.3 delivery protocol

Run bash start.sh for qualification, bash demo.sh for one synthetic delivery, or bash start.sh select with the six arguments above. Run inside the trusted release directory. Each qualifying run or delivery writes one output/returns/return-RUN.zip and prints its SHA-256. The benchmark invokes five runs. A manifest failure stops before executing any project code. Local Python, GNU date, Bash, intact trusted sources and writable storage are prerequisites.

The report additionally requires a unique pseudonymous delivery_id and UTC event_at and observed_at (Z, up to six fractional digits). The local freshness window is one hour from event to process start. Require event ≤ observation ≤ start. Only FIXTURE uses fixture_as_of for historical replay. Explicit readback uses the local clock. Use opaque public-safe identifiers. Never include secrets. Input bytes, free prose and raw diagnostic payloads are excluded from returns. A report SHA authenticates bytes only relative to the independent caller pin.

The output ZIP contains receipt.json, output.json and SHA256SUMS. A diagnostic_sha256 binds the canonical full result (sorted Python JSON with newline). output_sha256 binds the minimized returned bytes. A selected flow is a reference only. No step execution is inferred from a choice. Successful diagnosis exits 0 even when it finds gaps. A held selection exits 2. Qualification propagates its actual command exit. All receipts are partial, with acceptance false. A qualification receipt has no event or subject and lists generated file hashes on success.

Repeat delivery IDs are rejected by an exclusive marker within the same trusted output/returns directory, including after an interrupted attempt. Preserve this directory between runs. This is local duplicate protection only. A second demo in the same directory intentionally exits 2. Never clear markers to force acceptance. A new authorized observation needs its own delivery ID and independently pinned report.

Review [gaps](GAPS.md), [research](RESEARCH.md), [resources](RESOURCES.md) and [environment](OS.md). After reviewed edits regenerate cards with python3 -B refresh_cards.py before refreshing the manifest.

## Reading the qualification receipt

The existing receipt already records `started_at` and `ended_at` in UTC,
`exit_code`, the adoption manifest digest and the output digest. The
qualification modes of `bash start.sh` now include `test_run` in the same
`receipt.json`. Selection and Atlas diagnostics do not run the suite.

The new fields identify the Git commit, source state, Python version, digest
of the checked `SHA256SUMS` list and, when provided, the archive digest.
The runner counts the actual executions, failures, errors, skips, expected
failures and unexpected successes. Counts are null if composition failed or
the runner was interrupted before returning a result. The record contains
no machine name, checkout path, archive path or test output. See
[`$defs.testRun`](evidence.schema.json) for the nested object.

| Test outcome | Interpretation |
| --- | --- |
| `PASS` | Tests ran without skips or failures on the same clean Git revision and inputs at both observations. |
| `UNBOUND` | The checkout was modified, Git identity was unavailable, or the observations differed. |
| `INCOMPLETE` | The suite skipped tests or reported expected failures. |
| `FAILED` | Composition or tests failed, or the runner found no tests. |
| `INTERRUPTED` | The runner observed an interruption. A hard kill can leave no ZIP. |

Use the ZIP for this run ID only. A missing receipt is missing evidence.
An exit code of zero can accompany an unbound or incomplete run. The local
test outcome never grants acceptance or changes the production hold.

## 0.4 historical Atlas comparison

See [native evidence](NATIVE.md), [aggregate example](sample/atlas-redacted.json), [aggregate contract](readback.schema.json) and [receipt contract](event.schema.json). This mode reads only two JSON members and an independently pinned external inventory. Use absolute paths. Obtain the manifest SHA from the trusted release notice. The archive SHA must come independently from its owner. The inventory is expected.json from the approved r6.108 tools/ticket-reconciliation-0.2 package.

    bash start.sh atlas "$ARCHIVE" "$ARCHIVE_SHA256" "$EXPECTED" "$MANIFEST_SHA256"

One ZIP is produced under output/returns. Verify its printed digest before extraction. A second delivery of the same after-report is held. The archive and inventory stay outside this project. No lookup, repair, remote update or Atlas modification occurs. This historical mode intentionally handles only the pinned older all-HOLD report format and source r6.106-20270101-140712Z captured by the r6.107 readback. Different baselines, successful binding claims and incompatible structures require separate review. The normal select mode retains its freshness check.

The report pair provides observation times only. The receipt records event_at as null. No assumption of continuous coverage is valid. Correlation is derived from the archive digest and is local to this analysis. The primary counts are mutually exclusive. Additional transition rules do not inflate these counts. Reading an existing status is distinct from reproducing the original producer's identity or freshness checks. Even a successful comparison cannot authorize an operation.
