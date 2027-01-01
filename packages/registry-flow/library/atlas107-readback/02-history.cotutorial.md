# 48h target event projection

Repo: https://github.com/cotutorial/cotutorial ; PyPI: https://pypi.org/project/cotutorial/0.13.0/ . CLI compatibility 0.13.0; run `bash start.sh` with exact scope and optional verified owner report. Launcher extracts the single JSON block and invokes native `cotutorial run` with standard executor, read-only shell probe and receipt. No arbitrary Markdown execution. If absent or failed, direct deterministic fallback is explicitly marked. Use package START.md for arguments. Output only to run directory and return ZIP.

```json
{
  "schema": "cotutorial.tutorial/v1",
  "id": "atlas-readback-history",
  "generator": "atlas-scope",
  "title": "48h target event projection",
  "summary": "Read-only, no execution authority or sync",
  "steps": [
    {
      "id": "history",
      "title": "48h target event projection",
      "actor": "machine",
      "kind": "read",
      "depends_on": [],
      "requires_grant": false,
      "description": "Produces local observation only",
      "probe": {
        "type": "shell",
        "command": "python3 -I -B probe.py history",
        "expect": {
          "exit": 0,
          "stdout_contains": "ATLAS_PROBE_FINISHED history"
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
