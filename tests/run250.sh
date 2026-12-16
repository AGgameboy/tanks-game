#!/bin/bash
# Run from the repository root with the server listening at 127.0.0.1:8123.
set -euo pipefail
mkdir -p review250
node tests/missions.cjs
for suite in prices250 browser review expansion bosses coop240 rollback screens240 projectiles241 enemies250 briefing250 touch250 commanders250 refund250 turn250 picker250 art250 title217 lanes217; do
  echo "tests/$suite.py"
  python "tests/$suite.py"
done
python tests/balance.py > review250/balance.csv
test "$(wc -l <review250/balance.csv)" -eq 301
echo '300 stage stationary simulation OK'
python tests/campaign250.py > review250/campaign.csv
awk -F, 'NR>1 {if ($1!=NR-1 || $2=="uncleared")exit 1; if ($2>m)m=$2} END {if(NR!=301)exit 1; print "300 stages cleared by input bot; most attempts:",m}' review250/campaign.csv
