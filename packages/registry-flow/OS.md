# Local environment

The tested environment is Debian 13 x86_64 with Python 3.12.16. Exact kernel, Bash, coreutils, Git and detected tool availability are in [baseline](docs/baseline.json). Use a trusted Linux shell and writable output directory. Recheck clock synchronization before explicit readback. CPU and RAM quotas marked UNKNOWN must be verified locally. The included offline code uses the Python standard library. Rust and Docker instructions are in README.md.

The detector reports PATH tools. For 0.4 a separately verified scratch Rust toolchain was invoked by absolute path. See NATIVE.md. Docker and Podman were absent.
