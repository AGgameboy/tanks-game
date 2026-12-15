#!/bin/bash
# Serve the repository on 127.0.0.1:8123 before starting this suite.
set -euo pipefail
mkdir -p review240
node tests/missions.cjs
for suite in browser review expansion bosses coop240 rollback screens240; do
  echo "tests/$suite.py"
  python "tests/$suite.py"
done
python tests/balance.py > review240/balance.csv
test "$(wc -l <review240/balance.csv)" -eq 201
echo "Seeded 200-stage difficulty simulation OK"
