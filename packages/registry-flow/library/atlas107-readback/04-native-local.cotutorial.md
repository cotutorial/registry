# Bounded native local analytics

Repo: https://github.com/cotutorial/cotutorial ; PyPI: https://pypi.org/project/cotutorial/0.13.0/ . CLI compatibility 0.13.0; run `bash start.sh` with exact scope and optional verified owner report. Launcher extracts the single JSON block and invokes native `cotutorial run` with standard executor, read-only shell probe and receipt. No arbitrary Markdown execution. If absent or failed, direct deterministic fallback is explicitly marked. Use package START.md for arguments. Output only to run directory and return ZIP.

```json
{
  "schema": "cotutorial.tutorial/v1",
  "id": "atlas-readback-native-local",
  "generator": "atlas-scope",
  "title": "Bounded native local analytics",
  "summary": "Read-only, no execution authority or sync",
  "steps": [
    {
      "id": "native-local",
      "title": "Bounded native local analytics",
      "actor": "machine",
      "kind": "read",
      "depends_on": [],
      "requires_grant": false,
      "description": "Produces local observation only",
      "probe": {
        "type": "shell",
        "command": "python3 -I -B probe.py native-local",
        "expect": {
          "exit": 0,
          "stdout_contains": "ATLAS_PROBE_FINISHED native-local"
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
