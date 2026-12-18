#!/usr/bin/env bash
# Purpose: list the five web detection cases without sending HTTP requests.
# Requirements: Bash; DVWA_SESSION is optional and its value is never displayed.
# Run: DVWA_SESSION='<SESSION>' bash scripts/web_attacks.sh
set -euo pipefail

if [[ -n "${DVWA_SESSION:-}" ]]; then
  printf '%s\n' "DVWA_SESSION is set (value hidden)."
else
  printf '%s\n' "DVWA_SESSION is not set; no session-dependent test can be documented."
fi

# Rule 100021 (SOC-W1): Reflected XSS case.
# Rule 100022 (SOC-W2): Command injection case.
# Rule 100023 (SOC-W3): File inclusion case.
# Rule 100020 (SOC-A2): SQL injection case.
# Rule 100024 (SOC-W4): Web brute-force case.
for test_case in \
  "Reflected XSS" \
  "Command injection" \
  "File inclusion" \
  "SQL injection" \
  "Web brute force"
do
  printf 'NOT EXECUTED (safe placeholder): %s\n' "$test_case"
done
