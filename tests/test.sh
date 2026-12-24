#!/bin/sh
set -eu
mkdir -p /logs/verifier
echo 0 > /logs/verifier/reward.txt
python /tests/judge_core.py candidate --project /app --out /logs/verifier --reward /logs/verifier/reward.txt || {
  rc=$?
  if [ "$rc" -ne 1 ] || [ ! -s /logs/verifier/report.json ]; then exit "$rc"; fi
}
