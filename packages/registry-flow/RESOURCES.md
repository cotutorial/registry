# Resource plan

[Actual measurements](docs/baseline.json) and [method, dependency costs and comparison gates](docs/adoption.md). Run bash start.sh measure outside production. Reserve one CPU, 128 MiB and 8 MiB writable space per offline trial with 15 seconds maximum. Keep a separate retention budget for ZIPs and persistent deduplication markers. These are planning targets, not enforced isolation. No paid calls. Private owner data stays external. Native compilation and local model hardware remain unmeasured.

Atlas comparison limits archive input to 16 MB, inventory to 2 MB, 512 member names and 4 MB per report. No extraction. The baseline measures default offline runs only. The compiler and tests ran separately. Docker quotas are proposed, not measured.
