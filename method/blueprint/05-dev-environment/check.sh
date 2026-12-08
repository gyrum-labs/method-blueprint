#!/usr/bin/env bash
# check.sh — run the structural gates in gates.json (single source).
# Usage: check.sh [--intake|--delivery]   (default: all)
# Streams each gate's output live and tees everything to
# runs/<timestamp>-gates.log with a header (date, toolchain, mode).
set -uo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/.." && pwd)"
MODE="${1:-all}"
case "$MODE" in
--intake) MODE=intake ;;
--delivery) MODE=delivery ;;
all) ;;
*)
	echo "usage: check.sh [--intake|--delivery]" >&2
	exit 2
	;;
esac

mkdir -p "$DIR/runs"
LOG="$DIR/runs/$(date +%Y%m%d-%H%M%S)-gates.log"
{
	echo "== gates mode=$MODE root=$ROOT"
	echo "date: $(date -Is)"
	echo "go: $(go version 2>/dev/null || echo 'go not found')"
	echo "python3: $(python3 --version 2>/dev/null || echo 'python3 NOT FOUND')"
} | tee "$LOG"

python3 - "$DIR/gates.json" "$ROOT" "$MODE" <<'PYEOF' 2>&1 | tee -a "$LOG"
import json, subprocess, sys

spec = json.load(open(sys.argv[1]))
root, mode = sys.argv[2], sys.argv[3]
selected = [g for g in spec["gates"] if mode == "all" or g["when"] == mode]
if not selected:
    print(f"no gates selected for mode={mode}")
    sys.exit(2)

failed = 0
for gate in selected:
    print(f"== {gate['id']} ({gate['when']}): {gate['description']}", flush=True)
    r = subprocess.run(["bash", "-lc", gate["command"]], cwd=root)
    print(("   PASS " if r.returncode == 0 else f"   FAIL (exit {r.returncode}) ") + gate["id"], flush=True)
    if r.returncode != 0:
        failed += 1

print(f"\n{len(selected) - failed}/{len(selected)} gates passed (mode={mode})", flush=True)
sys.exit(1 if failed else 0)
PYEOF
exit "${PIPESTATUS[0]}"
