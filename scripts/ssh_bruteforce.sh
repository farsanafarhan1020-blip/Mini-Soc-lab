#!/usr/bin/env bash
# ssh_bruteforce.sh
# Purpose: five failed SSH logins from the attacker address (192.168.50.40).
# Triggers rule 100010 (SOC-A1) and the automatic firewall-drop for 300 s.
# Requirements: run on Kali. No valid password exists for "wronguser", so every attempt fails.
# Usage: ./ssh_bruteforce.sh
set -u

ATTACKER="192.168.50.40"
TARGET="192.168.50.20"

for i in 1 2 3 4 5; do
  echo "attempt $i from $ATTACKER"
  timeout 8 ssh -b "$ATTACKER" -o BatchMode=yes -o ConnectTimeout=3 \
    -o StrictHostKeyChecking=no wronguser@"$TARGET" 2>/dev/null
done

echo "Done. Check rule 100010 and rule 651 in the dashboard."
