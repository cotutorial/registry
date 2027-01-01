# Reproducing the native metadata check

Use trusted clean checkouts from versions on Linux amd64. The cotutorial-kernel crate has no external Rust dependencies. The test host had no system cargo, rustc or Docker. Debian 13.8 InRelease signatures were checked with sqv and the Debian archive keyring. The amd64 Packages.xz SHA-256 was be3d7d96a040eda0505c1808cccc67f183bbc05dff0842c50f88e6c396557412. Package digests in docs/debian-pins.txt were checked against this index before local extraction. Rust 1.85.1 ran in scratch only. No compiler, binary or package is distributed here.

With those independently verified packages already extracted by dpkg-deb -x into a common scratch directory, set T to its absolute usr directory. From the project root run

    K="$PWD/../cotutorial/crates/cotutorial-kernel"
    echo "33d71239bb7f50adcb668efa14740ce042791a9541d2b3a67d118d3ccd3e24fc  $K/src/lib.rs" | sha256sum -c -
    mkdir -p "$K/target/release"
    LD_LIBRARY_PATH="$T/lib/x86_64-linux-gnu" "$T/bin/rustc" --sysroot "$T" --edition 2021 --test "$K/src/lib.rs" -o "$K/target/kernel-tests"
    "$K/target/kernel-tests"
    LD_LIBRARY_PATH="$T/lib/x86_64-linux-gnu" "$T/bin/rustc" --sysroot "$T" --edition 2021 --crate-name cotutorial_kernel --crate-type cdylib -O "$K/src/lib.rs" -o "$K/target/release/libcotutorial_kernel.so"
    export PYTHONPATH="$PWD/../registry/src:$PWD/../cotutorial/src:$PWD/../uri2flow/uri2flow"
    bash start.sh --native

Observed ABI 1, source-dev kernel SHA-256 499c2b64ecc85a99517c2f15c672572b020fbb18107ff5ba1705f4918fafcfd2. Nine Rust tests passed. Native and offline operation and export objects matched on four flows. See docs/native.json for native plan digests. No wheel validation, execution receipt or Validator acceptance is implied.

Docker NOT_RUN. On a host with an independently approved cached image containing Python 3.12, Bash, coreutils and compatible glibc, use its immutable digest as IMAGE. Stage only the clean project and approved source checkouts with the compiled kernel. No owner files or credentials. Run from the project root.

    docker run --pull=never --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --cpus=1 --memory=128m --pids-limit=64 --tmpfs /tmp --tmpfs /app/output:size=8m -v "$PWD:/app:ro" -v "$PWD/../registry/src:/registry:ro" -v "$PWD/../cotutorial:/cotutorial:ro" -v "$PWD/../uri2flow/uri2flow:/uri2flow:ro" -e PYTHONPATH=/registry:/cotutorial/src:/uri2flow -w /app "$IMAGE" bash start.sh --native

This disposable check prints the receipt. To retain the ZIP use a dedicated empty writable volume for /app/output instead of tmpfs. Verify the printed digest and compare the native plans before promotion.
