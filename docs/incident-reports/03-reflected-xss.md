# 03 — Reflected XSS

- **Rule ID:** 100021 (SOC-W1)
- **MITRE ID:** T1059.007
- **Attacker / target:** Kali analyst `192.168.50.10` / Dell DVWA `192.168.50.20`
- **Command used:** Not provided; `<SESSION>` is the required session-value placeholder, not a usable cookie.
- **Detection time:** Under 1 second (reported; not independently verified)
- **Response:** Jira ticket and Telegram notification
- **Ticket:** SOC-N (replace only if the real Jira key is available)
- **Verification:** Not provided
- **Lessons:** Record original authorized lab evidence before claiming a detection result. The checked-in test script is intentionally non-executing.
