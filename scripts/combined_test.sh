#!/usr/bin/env bash
# Needs: an isolated lab and, if documenting a DVWA session, DVWA_COOKIE in the environment.
# Does: lists the six requested cases in order without sending attack traffic or printing cookie data.
set -euo pipefail

if [[ -n "${DVWA_COOKIE:-}" ]]; then
  printf '%s\n' "DVWA_COOKIE is set (value hidden)."
else
  printf '%s\n' "DVWA_COOKIE is not set; no session-dependent test can be documented."
fi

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
