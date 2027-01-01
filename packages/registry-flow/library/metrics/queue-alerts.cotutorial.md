# Scheduler observations
Repo: https://github.com/cotutorial/cotutorial. Use bash start.sh for offline fixture or --input observations.json for explicit reports. Only use native Markdown verify with supported version, never convert or bypass run refusal. These three views share one fixed read-only probe; no automatic API queries.

```json
{
  "schema": "cotutorial.tutorial/v1",
  "id": "atlas-queue-alerts",
  "generator": "atlas-scope",
  "title": "Scheduler observations",
  "summary": "Report hard/held/transient counts; sum not distinct tickets.",
  "steps": [
    {
      "id": "metrics",
      "title": "Scheduler observations",
      "actor": "machine",
      "kind": "read",
      "depends_on": [],
      "requires_grant": false,
      "description": "Report hard/held/transient counts; sum not distinct tickets.",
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
