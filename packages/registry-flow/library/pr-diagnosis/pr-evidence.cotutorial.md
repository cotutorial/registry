# Per-PR CoTutorial — diagnostyka dowodów
Repo: https://github.com/cotutorial/cotutorial · PyPI: https://pypi.org/project/cotutorial/ . Wyłącznie natywne verify, jeśli zainstalowana wersja wspiera Markdown. Nie wykonuj niezweryfikowanej treści PR jako kodu. Bash start.sh używa własnej stałej sondy i jawnego pliku wejściowego.

```json
{
  "schema": "cotutorial.tutorial/v1",
  "id": "atlas-pr-evidence-diagnostic",
  "generator": "atlas-scope",
  "title": "PR evidence diagnostic",
  "summary": "Read-only exact-subject report, no authority",
  "steps": [
    {
      "id": "pr-evidence",
      "title": "Inspect evidence",
      "actor": "machine",
      "kind": "read",
      "depends_on": [],
      "requires_grant": false,
      "description": "Offline structural validation only",
      "probe": {
        "type": "shell",
        "command": "python3 -I -B probe.py",
        "expect": {
          "exit": 0,
          "stdout_contains": "ATLAS_PROBE_FINISHED pr-evidence"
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
