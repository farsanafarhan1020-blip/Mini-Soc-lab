# 02 — SQL injection

- **Rule ID:** 100020 (SOC-A2)
- **MITRE ID:** T1190
- **Attacker / target:** Kali analyst `192.168.50.10` / Dell DVWA `192.168.50.20`
- **Command used:** Not provided; `<SESSION>` is the required session-value placeholder, not a usable cookie.
- **Detection time:** About 1.8 seconds (reported; not independently verified)
- **Response:** Jira ticket, Telegram notification, temporary firewall block
- **Ticket:** SOC-N (replace only if the real Jira key is available)
- **Verification:** Not provided
- **Lessons:** Record original authorized lab evidence before claiming a detection result. The checked-in test script is intentionally non-executing.
