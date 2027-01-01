#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export CF_LOCAL_START="$(date -u +%Y-%m-%dT%H:%M:%S.%6NZ)"
sha256sum --quiet -c SHA256SUMS
case "${1:-}" in
 measure) exec python3 -IB measure.py ;;
 atlas) shift; exec python3 -EBs delivery.py atlas 0 "$@" ;;
 select) shift; exec python3 -EBs delivery.py select 0 "$@" ;;
 --native) mode=native ;;
 '') mode=replay ;;
 *) exit 2 ;;
esac
exec python3 -EBs delivery.py qualify "$mode" "$@"
