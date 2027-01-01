# Evidence needed before adoption

| Anomaly | Flow card | Missing evidence and boundary |
|---|---|---|
| SOURCE_INTEGRITY, READBACK_GAP | [Inventory](docs/inventory.md) | Pinned base, source digests and verified inventory. Selection only. |
| HISTORY_GAP | [Inventory](docs/inventory.md) | Ordered history and as-of cutoff. Selection only. |
| LOCAL_IDENTITY, REMOTE_IDENTITY | [Tickets](docs/tickets.md) | Local canonical row, remote repository, node, URL and managed text. Selection only. |
| RECEIPT_GAP | [Tickets](docs/tickets.md) | Original receipt bytes, hash and history. Selection only. |
| REOPENED | [Tickets](docs/tickets.md) | Fresh remote state and event after closure. No automatic repair. |
| QUEUE_ALERT | [Metrics](docs/metrics.md) | Positive alert and unique heartbeat. Local aggregate only. |
| PR_GAP, CI_EVIDENCE | [Pull request](docs/pull-request.md) | Exact subject and checks, current policy, environment and independent Validator. Local structural diagnosis only. |

No private ticket inventory was imported. Each card binds an existing ticket externally through canonical ID and explicit scope. The registered enum is declared by a pinned observer. The selector does not infer truth from model output. No live journal, globally durable deduplication, grants, deployment receipts or independent acceptance are provided. Production HOLD.

Full native metadata import PASS in source-dev mode. Signed distribution and runtime operations remain unqualified. Docker NOT_RUN. Live Registry, Subactor discovery, URI Bus, production and private packages NOT_RUN. Require the approved private installation and export pin only for the live identity stage. Follow docs/adoption.md for the native gates.

## Atlas history

The historical primary split is 142 unverified routes, 47 absent remote observations, 37 unverified remote identities or freshness, 20 missing or stale receipts and 10 repository-scoped native IDs. Fourteen canonical rows require aliases. None of these facts establishes a failed operation. Two observations had identical reported identifiers and states. Intervening changes remain unknown. Reported strict counts exclude the ten native IDs even when the 0.2 namespace check recognizes their format. Require native history and identity receipts before improving confidence. The analyzer verifies no complete receipt in this historical format.
