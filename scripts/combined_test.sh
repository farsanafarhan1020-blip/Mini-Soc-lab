#!/usr/bin/env bash
# Purpose: list the six requested detection cases without generating attack traffic.
# Requirements: Bash; DVWA_SESSION is optional and its value is never displayed.
# Run: DVWA_SESSION='<SESSION>' bash scripts/combined_test.sh
set -euo pipefail

if [[ -n "${DVWA_SESSION:-}" ]]; then
  printf '%s\n' "DVWA_SESSION is set (value hidden)."
else
  printf '%s\n' "DVWA_SESSION is not set; no session-dependent test can be documented."
fi

# Rule 100010 (SOC-A1): SSH brute-force case.
# Rule 100020 (SOC-A2): SQL injection case.
# Rule 100021 (SOC-W1): Reflected XSS case.
# Rule 100022 (SOC-W2): Command injection case.
# Rule 100023 (SOC-W3): File inclusion case.
# Rule 100024 (SOC-W4): Web brute-force case.
for test_case in \
  "SSH brute force" \
  "SQL injection" \
  "Reflected XSS" \
  "Command injection" \
  "File inclusion" \
  "Web brute force"
do
  printf 'NOT EXECUTED (safe placeholder): %s\n' "$test_case"
done
