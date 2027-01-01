# Atlas ticket reconciliation
https://github.com/cotutorial/cotutorial · https://pypi.org/project/cotutorial/ · https://github.com/semcod/planfile
See START.md for bash start.sh, native full-history export, exact source, verified receipt and before/after inputs. Native qualification only with supported verify.

```json
{
  "schema": "cotutorial.tutorial/v1",
  "id": "atlas-ticket-reconciliation-qualification",
  "generator": "atlas-scope",
  "title": "Ticket reconciliation qualification",
  "summary": "Verify deterministic ID mapping on isolated fixtures; no remote writes or sync.",
  "steps": [
    {
      "id": "ticket-reconciliation",
      "title": "Ticket reconciliation contract checks",
      "actor": "machine",
      "kind": "read",
      "depends_on": [],
      "requires_grant": false,
      "description": "35 fixtures; live result requires explicitly supplied fresh evidence.",
      "probe": {
        "type": "shell",
        "command": "python3 -I -B selfcheck.py",
        "expect": {
          "exit": 0,
          "stdout_contains": "ATLAS_PROBE_FINISHED ticket-reconciliation"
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
