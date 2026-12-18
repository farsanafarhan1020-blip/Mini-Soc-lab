# Incident Report 01: SSH Brute Force

**Rule ID:** 100010 (SOC-A1) | **Level:** 10 | **MITRE:** T1110, Brute Force (Credential Access)
**Attacker:** 192.168.50.40 | **Target:** Ubuntu-server (192.168.50.20), SSH port 22
**Date:** 17 Dec 2026 (all times UTC)

## 1. Attack
Five failed SSH logins for the username `wronguser` from `192.168.50.40`, sent with:

```
for i in 1 2 3 4 5; do ssh -b 192.168.50.40 -o PubkeyAuthentication=no wronguser@192.168.50.20; done
```

## 2. Detection
- Attack burst: 12:48:30 (four attempts logged on the Dell, each `Invalid user wronguser`)
- Alert fired: 12:48:32.719, rule 100010, `firedtimes` 1
- **Time to detect: about 2.7 seconds** (journal resolution is one second; range 2 to 3 s)
- Evidence: rule 100010 alert JSON; dashboard screenshot

## 3. Triage
- Source 192.168.50.40, user `wronguser`, port 44737. Consistent with the attacker address.
- Severity: level 10 (high), confirmed.
- False positive: no. The source was the lab attacker address and the attempts were all failures against an unknown user.

## 4. Response
- Jira ticket: SOC-40 in SOC Alert Manager
- Telegram notification: received
- Automatic block: firewall-drop executed at 12:48:32 (rule 651 logged 12:48:34.467)
- **Time to respond: about 1.7 seconds** (alert to block logged)
- Block duration: 300 seconds, then automatic release
- Firewall verification: `DROP all -- 192.168.50.40` present in iptables on the Dell

## 5. Verification
- Attacker (192.168.50.40) refused: connection timed out, no password prompt
- Analyst (192.168.50.10) still reachable: password prompt shown

## 6. Lessons and improvements
- The alert arrives within seconds because the rule counts failures across short windows. A single reused address is easy to block; distributed attacks from many addresses would need rate limiting in addition.
- Automatic blocking is only safe because the analyst address is on the allowlist. Without it, a mistaken block could lock out the operator.
