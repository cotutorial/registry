# Outcome and decision evidence
Repo: https://github.com/cotutorial/cotutorial. Use bash start.sh for offline fixture or --input observations.json for explicit reports. Only use native Markdown verify with supported version, never convert or bypass run refusal. These three views share one fixed read-only probe; no automatic API queries.

```json
{
  "schema": "cotutorial.tutorial/v1",
  "id": "atlas-result-gaps",
  "generator": "atlas-scope",
  "title": "Outcome and decision evidence",
  "summary": "Read-only recommendations; no model dispatch, authorization, merge or effect.",
  "steps": [
    {
      "id": "metrics",
      "title": "Outcome and decision evidence",
      "actor": "machine",
      "kind": "read",
      "depends_on": [],
      "requires_grant": false,
      "description": "Read-only recommendations; no model dispatch, authorization, merge or effect.",
      "probe": {
        "type": "shell",
        "command": "python3 -I -B metrics.py",
        "expect": {
          "exit": 0,
          "stdout_contains": "ATLAS_PROBE_FINISHED metrics"
        }
      },
      "actions": [],
      "bang_links": [],
      "bang_commands": [],
      "status": "pending"
    }
  ]
}
```
