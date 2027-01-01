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
qualify() {
 if [[ "$mode" == native ]]; then
    python3 -B -m wellmanifest_registry.cli check steps.registry.policy >&2 || return $?
    python3 -B compose.py "$@" || return $?
 else
    python3 -EBs compose.py || return $?
 fi
 python3 -EBs -m unittest -v test_flow test_delivery test_atlas
}
rc=0
[[ "${2:-}" == --contract ]] && evidence_mode=contract || evidence_mode=$mode
qualify "$@" || rc=$?
exec python3 -EBs delivery.py "$evidence_mode" "$rc"
