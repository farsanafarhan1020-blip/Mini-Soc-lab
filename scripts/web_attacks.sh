#!/usr/bin/env bash
# Needs: an isolated lab; DVWA_COOKIE may be set in the environment and is never displayed.
# Does: labels five web test cases without HTTP requests or exploit payloads.
set -euo pipefail

if [[ -n "${DVWA_COOKIE:-}" ]]; then
  printf '%s\n' "DVWA_COOKIE is set (value hidden)."
else
  printf '%s\n' "DVWA_COOKIE is not set; no session-dependent test can be documented."
fi

for test_case in \
  "SQL injection" \
  "Reflected XSS" \
  "Command injection" \
  "File inclusion" \
  "Web brute force"
do
  printf 'NOT EXECUTED (safe placeholder): %s\n' "$test_case"
done
