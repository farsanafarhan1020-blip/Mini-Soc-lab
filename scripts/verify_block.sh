#!/usr/bin/env bash
# verify_block.sh
# Purpose: check that the attacker (192.168.50.40) is refused and the analyst (192.168.50.10) is not.
# Requirements: run on Kali. The iptables check is printed as a reminder, because it runs on the Dell.
#
# How to read the result:
#   "timed out"          -> no answer from the Dell: the attacker is blocked
#   "Permission denied"  -> the server answered: the address is reachable (not blocked)
set -u

TARGET="192.168.50.20"
ATTACKER="192.168.50.40"
ANALYST="192.168.50.10"

classify() {
  case "$1" in
    *"timed out"*)       echo "BLOCKED (no response from target)" ;;
    *"Permission denied"*) echo "REACHABLE (target answered)" ;;
    *)                   echo "UNCLEAR: $1" ;;
  esac
}

echo "== Attacker $ATTACKER: expect BLOCKED within the 300 s window =="
out_att=$(timeout 15 ssh -b "$ATTACKER" -o BatchMode=yes -o ConnectTimeout=5 \
  -o StrictHostKeyChecking=no wronguser@"$TARGET" 2>&1)
echo "$(classify "$out_att")"
echo

echo "== Analyst $ANALYST: expect REACHABLE (allowlisted) =="
out_ana=$(timeout 15 ssh -b "$ANALYST" -o BatchMode=yes -o ConnectTimeout=5 \
  -o StrictHostKeyChecking=no wronguser@"$TARGET" 2>&1)
echo "$(classify "$out_ana")"
echo

echo "== Firewall on the Dell: run this there =="
echo "sudo iptables -L INPUT -n | grep $ATTACKER"
echo "Expected: DROP all -- $ATTACKER 0.0.0.0/0 (present for 300 s after the block)"
