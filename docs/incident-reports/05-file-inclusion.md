# Incident Report 05: Local File Inclusion (Path Traversal)

**Rule ID:** 100023 (SOC-W3) | **Level:** 10 | **MITRE:** T1083, File and Directory Discovery (Discovery)
**Attacker:** 192.168.50.10 (analyst address, Firefox browser) | **Target:** Ubuntu-server (192.168.50.20), DVWA at Low security, `/DVWA/vulnerabilities/fi/`
**Date:** 17 Dec 2026 (all times UTC)

## 1. Attack
The `page` parameter of the file inclusion page was changed in the browser's address bar to climb out of the web folder and read a system file:

```
http://192.168.50.20/DVWA/vulnerabilities/fi/?page=../../../../etc/passwd
```

The server returned HTTP 200 with 1505 bytes, which fits the contents of `/etc/passwd`.

## 2. Detection
- Request logged by Apache: 10:53:22
- Alert fired: 10:53:23.458, rule 100023, level 10
- **Time to detect: about 1.5 seconds** (Apache timestamps have one-second resolution)
- Evidence: rule 100023 alert JSON; Apache log line showing `page=../../../../etc/passwd`

## 3. Triage
- Source 192.168.50.10, request to the file inclusion page with `../` sequences and a target of `etc/passwd`.
- Severity: level 10 (high), confirmed.
- False positive: no. A legitimate request would name a page file, not climb four folders to a system file.

## 4. Response
- Jira ticket: SOC-19 in SOC Alert Manager
- Telegram notification: received
- Automatic block: not applied. The source is on the allowlist (192.168.50.10) by design.
- Time to respond: not applicable; response is notification only.

## 5. Verification
- Analyst address (192.168.50.10) remains reachable, confirming the allowlist protects the operator.
- Notification path confirmed by the Telegram message and Jira ticket.

## 6. Lessons and improvements
- The rule matches path traversal patterns in the URL. A different encoding of the same attack could slip past a simple pattern, so rules like this need regular tuning.
- Detection comes after the file has already been served (HTTP 200). The real fix is in the application: allow only a fixed list of page names and never pass user input into a file path.
- This test used a browser rather than curl, which shows the detection does not depend on the attack tool.
