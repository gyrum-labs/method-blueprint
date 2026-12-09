#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 -B -m unittest discover -s method/golden-rules -p '*_test.py'
python3 -B method/arch_extract_test.py

scratch="$(mktemp -d)"
trap 'rm -rf -- "$scratch"' EXIT
project="$scratch/project"
python3 method/blueprint/duplicate-project.py "$project" "Test Project"
python3 -m json.tool "$project/05-dev-environment/gates.json" >/dev/null
test -s "$project/intent/DECISIONS.md"
test -s "$project/intent/ASSUMPTIONS.md"
grep -q 'Test Project' "$project/01-spec/requirements.md"
if python3 method/blueprint/duplicate-project.py "$project" "Second Project" >"$scratch/retry.log" 2>&1; then
  echo "The duplicator accepted an occupied destination" >&2
  exit 1
fi
grep -q 'refusing non-empty destination' "$scratch/retry.log"
