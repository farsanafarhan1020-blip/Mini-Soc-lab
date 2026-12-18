# Incident Report 03: Reflected XSS

**Rule ID:** 100021 (SOC-W1) | **Level:** 10 | **MITRE:** T1059.007, JavaScript (Execution)
**Attacker:** 192.168.50.10 (analyst address, browser or curl test) | **Target:** Ubuntu-server (192.168.50.20), DVWA at Low security, `/DVWA/vulnerabilities/xss_r/`
**Date:** 17 Dec 2026 (all times UTC)

## 1. Attack
A script payload sent in the `name` parameter of the reflected XSS page:

```
curl --interface 192.168.50.10 -G "http://192.168.50.20/DVWA/vulnerabilities/xss_r/" \
  --data-urlencode "name=<script>alert(1)</script>" -b "PHPSESSID=...; security=low"
```

The session cookie is omitted here.

## 2. Detection
- Request logged by Apache: 12:48:30
- Alert fired: 12:48:30.468, rule 100021, level 10
- **Time to detect: under 1 second** (Apache timestamps have one-second resolution)
- Evidence: rule 100021 alert JSON; Apache log line showing the encoded payload `%3Cscript%3Ealert%281%29%3C%2Fscript%3E`

## 3. Triage
- Source 192.168.50.10, request to the reflected XSS page with a script tag in the parameter.
- Severity: level 10 (high), confirmed.
- False positive: no. The payload is a script injection and the server returned 200 with the input reflected.

## 4. Response
- Jira ticket: SOC-37 in SOC Alert Manager
- Telegram notification: received
- Automatic block: not applied. The source is on the allowlist (192.168.50.10) by design, so the analyst address cannot be blocked.
- Time to respond: not applicable for this attack; response is notification only.

## 5. Verification
- Analyst address (192.168.50.10) remains reachable, which confirms the allowlist is protecting the operator.
- The notification path was confirmed by the Telegram message and the Jira ticket.

## 6. Lessons and improvements
- Reflected XSS depends on the server echoing input. Output encoding in the application would stop the script from running, and a detection rule only records the attempt.
- Blocking an address is not an effective control against XSS, because the payload can come from any browser. The stronger response is a web application firewall or fixing the input handling.
