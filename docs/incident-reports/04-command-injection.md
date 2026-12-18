# Incident Report 04: OS Command Injection

**Rule ID:** 100022 (SOC-W2) | **Level:** 10 | **MITRE:** T1190, Exploit Public-Facing Application (Initial Access)
**Attacker:** 192.168.50.10 (analyst address) | **Target:** Ubuntu-server (192.168.50.20), DVWA at Low security, `/DVWA/vulnerabilities/exec/`
**Date:** 17 Dec 2026 (all times UTC)

## 1. Attack
A command appended to the IP address parameter of the ping tool:

```
curl --interface 192.168.50.10 -G "http://192.168.50.20/DVWA/vulnerabilities/exec/" \
  --data-urlencode "ip=127.0.0.1; id" --data-urlencode "Submit=Submit" -b "PHPSESSID=...; security=low"
```

The session cookie is omitted here. The server returned HTTP 200 with the output of `id` in the page.

## 2. Detection
- Request logged by Apache: 12:48:30
- Alert fired: 12:48:30.468, rule 100022, level 10
- **Time to detect: under 1 second** (Apache timestamps have one-second resolution)
- Evidence: rule 100022 alert JSON; Apache log line showing `ip=127.0.0.1%3B+id`

## 3. Triage
- Source 192.168.50.10, request to the command execution page with a shell separator (`;`) and a command in the parameter.
- Severity: level 10 (high), confirmed.
- False positive: no. The parameter contains a shell command appended to an expected IP address.

## 4. Response
- Jira ticket: SOC-38 in SOC Alert Manager
- Telegram notification: received
- Automatic block: not applied. The source is on the allowlist (192.168.50.10) by design.
- Time to respond: not applicable; response is notification only.

## 5. Verification
- Analyst address (192.168.50.10) remains reachable, confirming the allowlist protects the operator.
- Notification path confirmed by the Telegram message and Jira ticket.

## 6. Lessons and improvements
- The rule matches the exec page path, so it fires on any request to that page, including legitimate ones. It detects the use of the page, not the malicious payload itself.
- The Apache access log records the query string, but POST bodies are not logged, so a form submitted by POST would not show its payload. Command injection is best handled by removing shell calls from the application or validating input strictly.
- Blocking the source is not a complete fix, since the attack could come from any address. The correct response is to patch the input handling.
