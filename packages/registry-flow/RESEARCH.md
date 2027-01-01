# Reader reuse and local model work

See [reviewed public revisions and runtime roles](docs/adoption.md) and versions. Reproduced the [Graph evidence probe](https://github.com/uritime/urt/blob/34db66457d2e4fa8e967329de203bdb435ecc1b4/packages/urt-artifact-graph/EVIDENCE.md) against URTLog 3e4f11ba38341eb6ac3466de12d3537b55e708d6 and URI Bus 3cf02e9e964bce6a049826583c7bf1e00064b2bb. The probe checks reader and recipe digests. From that Graph package with trusted absolute checkout paths run

    export PYTHONPATH="$PWD/src:$URTLOG/src:$URIBUS/src"
    python3 -BSP tools/check_event_projection.py --example > "$OUT/pr-projection.json"
    cmp "$OUT/pr-projection.json" "$PROJECT/sample/pr-projection.json"

Eight synthetic observations retain distinct event and observation times, including nanosecond precision. Their in-memory references never assert live persistence. The local receipt is separate. Existing traces use the same upstream probe with --input and independently supplied --sha256. Do not bundle private traces.

The proposed owner target is cotutorial/registry. Public lookup returned HTTP 404, which leaves private existence unresolved. Before creation require authenticated existence and ownership checks, exact scope grant and governed New Project. No repository, write or publication is authorized by these files.

A local LLM can suggest a registered anomaly and next evidence from minimized material. It must never supply caller pins or grants. Evaluate offline on held-out redacted examples, recording model digest, prompt revision, false positives, missed gaps, resource cost and latency against the deterministic baseline. Reject any unauthorized execution, acceptance, input leakage, dropped HOLD or degraded contract. Require independent review and a measured benefit before enabling suggestions. No model was installed or run.

## Atlas comparison

The unchanged r6.108 bridge groups 47 READBACK_GAP and 209 RECEIPT_GAP selections. Version 0.4 reproduces that split using the same pinned flow definitions. qualifier.py retains exact selected lines of the existing 0.2 reconcile.py, SHA-256 9620560b3c8bb95b87faeb9f2eabdb815506ad876aa537991cf29008384b8ea1. Both the original package and the delta carry that digest. The full file has a private default path and remains external. Scope identities and alias mapping are checked against the independent inventory. The shared history step is referenced by both routes. Historical comparison is a local metadata operation only.

Compare local model suggestions against the aggregate categories and synthetic transition negatives. Distinguish duplicate observation from repeated delivery, missing evidence from failure and closed-to-open from identity replacement. Reject unverified aliases and model-supplied commands. A local model must never receive private archives or resolve grants. The proposed cotutorial/registry target remains subject to governed New Project and an authenticated existence check.
