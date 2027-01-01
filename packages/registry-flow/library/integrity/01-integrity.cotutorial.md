# Spójność i kompletność wejścia

Repo: https://github.com/cotutorial/cotutorial ; PyPI: https://pypi.org/project/cotutorial/0.13.0/ . Uruchomienie przez `bash start.sh --events /absolute/events.json --out /absolute/readbacks`. Szczegóły START.md.

```json
{
  "schema": "cotutorial.tutorial/v1",
  "id": "communication-audit-integrity",
  "generator": "atlas-scope",
  "title": "Spójność i kompletność wejścia",
  "summary": "Read-only diagnostics; no side effects",
  "steps": [
    {
      "id": "integrity",
      "title": "Spójność i kompletność wejścia",
      "actor": "machine",
      "kind": "read",
      "depends_on": [],
      "requires_grant": false,
      "description": "Only aggregate output",
      "probe": {
        "type": "shell",
        "command": "python3 -I -B probe.py integrity",
        "expect": {
          "exit": 0,
          "stdout_contains": "COMM_PROBE_FINISHED integrity"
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
