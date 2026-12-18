# 01 — SSH brute force

- **Rule ID:** 100010 (SOC-A1)
- **MITRE ID:** T1110
- **Attacker / target:** Kali attacker `192.168.50.40` / Dell `192.168.50.20`
- **Command used:** Not provided; `<SESSION>` is the required session-value placeholder, not a usable cookie.
- **Detection time:** About 2.7 seconds (reported; not independently verified)
- **Response:** Jira ticket, Telegram notification, temporary firewall block
- **Ticket:** SOC-N (replace only if the real Jira key is available)
- **Verification:** Not provided
- **Lessons:** Record original authorized lab evidence before claiming a detection result. The checked-in test script is intentionally non-executing.
