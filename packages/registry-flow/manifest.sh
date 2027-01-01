find . -type f ! -path './output/*' ! -path '*/__pycache__/*' ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
