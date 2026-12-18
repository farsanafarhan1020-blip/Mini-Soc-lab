# Incident Report 06: Web Login Brute Force

**Rule ID:** 100024 (SOC-W4), base rule 100025 | **Level:** 10 | **MITRE:** T1110, Brute Force (Credential Access)
**Attacker:** 192.168.50.10 (analyst address) | **Target:** Ubuntu-server (192.168.50.20), DVWA at Low security, `/DVWA/vulnerabilities/brute/`
**Date:** 17 Dec 2026 (all times UTC)

## 1. Attack
Five wrong passwords for the user `admin`, sent in one burst against the DVWA login page:

```
for i in 1 2 3 4 5; do
  curl -s -o /dev/null --interface 192.168.50.10 -G "http://192.168.50.20/DVWA/vulnerabilities/brute/" \
    --data-urlencode "username=admin" --data-urlencode "password=wrong$i" \
    --data-urlencode "Login=Login" -b "PHPSESSID=...; security=low"
done
```

The session cookie is omitted here.

## 2. Detection
- Attempts 1 to 5 logged by Apache: 14:27:31 (all within the same second)
- Each attempt matched base rule 100025 (level 3), which records it quietly with no ticket or message
- Alert fired: 14:27:31.479, rule 100024, level 10, after the fifth attempt in the 120-second window
- **Time to detect: under 1 second** from the fifth attempt (Apache timestamps have one-second resolution)
- Evidence: rule 100024 alert JSON, whose `previous_output` lists attempts wrong1 to wrong4; dashboard search `rule.id: 100025` showing the quiet base events

## 3. Triage
- Source 192.168.50.10, five requests with the same username and different passwords, which matches a password-guessing pattern.
- Severity: level 10 (high), confirmed.
- False positive: unlikely in this lab. In a real system, a user who mistypes a password five times could trigger it, so the threshold would need tuning.

## 4. Response
- Jira ticket: SOC-43 in SOC Alert Manager (one ticket for the five attempts)
- Telegram notification: received
- Automatic block: not applied. The source is on the allowlist (192.168.50.10) by design.
- Time to respond: not applicable; response is notification only.

## 5. Verification
- Single attempts produced no ticket or message, which confirms the threshold works.
- Analyst address (192.168.50.10) remains reachable, confirming the allowlist protects the operator.

## 6. Lessons and improvements
- The first version of this rule alerted on every attempt. Splitting it into a quiet base rule (100025) and a threshold rule (100024) removed that noise.
- Wazuh drops a rule whose parent is defined later in the file. The base rule had to be moved above the threshold rule before it loaded.
- The rule counts requests to the login page and cannot tell a failed login from a successful one, since both return HTTP 200. A real deployment would also check the response, or log the application's own authentication events.
- Blocking is a sensible next step for this attack. It is off here only because the test came from the allowlisted analyst address.
