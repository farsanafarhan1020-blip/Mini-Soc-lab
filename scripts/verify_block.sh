#!/usr/bin/env bash
# Needs: an authorized lab host with sudo, iptables, and ping available.
# Does: checks for 192.168.50.40 in INPUT and tests reachability to 192.168.50.10.
set -euo pipefail

block_ok=0
ping_ok=0

if sudo iptables -L INPUT -n | grep -Fq '192.168.50.40'; then
  printf '%s\n' "Found 192.168.50.40 in the INPUT chain."
  block_ok=1
else
  printf '%s\n' "Did not find 192.168.50.40 in the INPUT chain."
fi

if ping -c 3 192.168.50.10; then
  printf '%s\n' "192.168.50.10 is reachable."
  ping_ok=1
else
  printf '%s\n' "192.168.50.10 is not reachable."
fi

if (( block_ok == 0 || ping_ok == 0 )); then
  exit 1
fi
