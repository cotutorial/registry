# Local adoption and evidence gates

[Inventory](inventory.md) · [Metrics](metrics.md) · [Pull request](pull-request.md) · [Tickets](tickets.md)

## Resource inventory and cost

Run `bash start.sh measure` on a trusted Linux host with Bash, GNU sha256sum and Python 3.11+. No pip package is required for offline replay. The JSON contains OS, kernel, architecture, tool versions, CPU affinity, cgroup limits where exposed, five sequential entry point times, maximum individual child RSS, total child CPU time and logical asset/output bytes. See [measured baseline](baseline.json). Affinity does not establish quota. RSS does not measure aggregate container memory.

Suggested offline trial budget per run: 1 CPU, 128 MiB RAM, 8 MiB working output, 15 seconds, zero network calls or paid inference. Two evidence files of up to 1,000,000 bytes each. Apply limits externally. Only the measurement timeout and selector file limits are implemented here. Native build cost and hosted rates are unknown. Estimate compute cost as CPU seconds times local rate plus memory, storage and operator time. No production forecast follows from fixture timing.

## Public source research

Core checkouts are pinned in ../versions. Wellmanifest compiles the policy and reads the projection. CoTutorial discovers workspace operations and imports metadata. URI2Flow composes the typed graph. URT Graph consumes a separately pinned public export. The temporal store supplies no operation authority. Additional public README findings are linked at reviewed revisions.

* [ApiFit](https://github.com/semcod/apifit/blob/a04ddd76815fe348618a503080b1305fd137b61a/README.md) matches API contracts and translates between transports.
* [URIRun](https://github.com/dockuri/urirun/blob/57ae471f178074b46f0f86215b1e2edb2194ca5a/README.md) binds URI commands to existing handlers. Use the dockuri checkout for references mentioning if-uri.
* [URI3](https://github.com/tellmesh/uri3/blob/ba749ea230524f4a6f2419a82384a338b8a1804b/README.md) resolves, validates and routes plans.
* [URI2Ops](https://github.com/tellmesh/uri2ops/blob/75b3bd0eb23d2d5787f99536fd0286f8fe39efc7/README.md) provides operator execution. The reported OneDev failure requires new exact-revision evidence. No production qualification here.
* [URIReactor](https://github.com/uritime/urireactor/blob/06065781d195604284a7d4f422cb6d4d4b6f1510/README.md) is an experimental library for durable event → policy → route → plan → executor → receipt. No running service is assumed.

These optional components were researched only. Private inputs for later live adoption include the approved Subactor discovery installation if restricted, the owner's actual evidence, independent export pin and execution grants. Keep all outside this tree. No private dependency is required for offline tests. The externally pinned qualifier is optional.

## Same-contract replacement

Prefer a locally installed implementation when measured against the same trusted pins. In separate clean environments run the identical entry point, synthetic positives, malformed inputs, graph negatives and no-authority tests. Compare canonical operation order, edge URNs, metadata, export digest, HOLD decisions and diagnostics byte for byte. Record exact library and ABI versions, host limits, five repeated measurements and costs for each candidate. Accept only with identical semantics and no added effects, within budget and with a repeated improvement in median time, memory or maintenance cost. Otherwise retain the pinned version. Change the trusted dependency environment only. Never load a module selected by report or ticket text.

## Native acceptance

1. Independently approve the archive and adoption.json hashes. Verify files and flow pins. Bind the canonical ticket, exact subject revision, report, input, UTC cutoff and correlation.
2. Follow README native commands. Require the official projection source checks, URI2Flow export and full Rust-backed import, no execution allowed, canonical DAG equality and the negative suite. Contract-only extraction cannot satisfy this gate.
3. Reproduce in a pinned isolated image with no network, credentials or production mounts. Record image digest, toolchain, exit statuses, output hashes and measured limits. Run Graph REGISTRY.md with approved readers and independent export pin.
4. Require matching independent Validator evidence and explicit policy grant before any authorized operation in the existing runtime. Record exact operation, subject, execution receipt and historical linkage. Unknown evidence, red checks, drift or missing approval keep HOLD. This package never issues that grant.
