# Mini SOC Lab: Attack Detection and Incident Response

A small Security Operations Center built on two laptops. An attack is launched against a deliberately vulnerable web and SSH target, detected by custom Wazuh rules, routed through an n8n workflow that opens a Jira ticket and sends a Telegram alert, and contained by an automatic firewall block.

![Mini SOC lab architecture](docs/diagrams/architecture.svg)

## What it demonstrates

- Custom detection rules with MITRE ATT&CK mapping
- Log collection from `journald` and Apache, forwarded by a Wazuh agent
- SOAR-style response with n8n, Jira Cloud and Telegram
- Automatic containment with `firewall-drop`, plus an analyst allowlist so the operator cannot be blocked
- Measured detection and response times, documented per attack

## How it works

1. An attack reaches the target (Ubuntu Server, `192.168.50.20`) over SSH or HTTP.
2. The Wazuh agent forwards the log line to the manager on TCP `1514`.
3. A custom rule matches and raises an alert.
4. The manager posts the alert to an n8n webhook on port `5678`.
5. n8n creates a Jira ticket and sends a Telegram message.
6. For SSH brute force and SQL injection, the manager runs `firewall-drop` on the target, blocking the attacker `192.168.50.40` for 300 seconds.

## Results

| Attack | Rule | MITRE ATT&CK | Response | Time to detect | Time to respond |
|---|---|---|---|---|---|
| SSH brute force | 100010 (SOC-A1) | T1110 | Ticket, Telegram, block | ~2.7 s | ~1.7 s |
| SQL injection | 100020 (SOC-A2) | T1190 | Ticket, Telegram, block | ~1.8 s | ~2.0 s |
| Reflected XSS | 100021 (SOC-W1) | T1059.007 | Ticket, Telegram | < 1 s | n/a (allowlisted source) |
| OS command injection | 100022 (SOC-W2) | T1190 | Ticket, Telegram | < 1 s | n/a (allowlisted source) |
| File inclusion | 100023 (SOC-W3) | T1083 | Ticket, Telegram | see report | n/a (allowlisted source) |
| Web login brute force | 100024 (SOC-W4) | T1110 | Ticket, Telegram after 5 attempts | see report | n/a (allowlisted source) |

Timings come from alert logs in UTC. Journal and Apache timestamps have one-second resolution, so detection times are approximate. Full evidence is in [`docs/incident-reports/`](docs/incident-reports/).

## Lab environment

| Component | Details |
|---|---|
| Analyst and attacker | Kali Linux on a bare-metal laptop, `192.168.50.10` (analyst) and `192.168.50.40` (attacker) |
| Target | Ubuntu Server 26.04.1 LTS, `192.168.50.20`, Apache, DVWA (Low), OpenSSH, Wazuh agent |
| SIEM | Wazuh 4.14.11 server in a VirtualBox VM, `192.168.50.30`, dashboard on `443` |
| SOAR | n8n in Docker on the analyst laptop, port `5678` |
| Ticketing | Jira Cloud, SOC Alert Manager project |
| Notification | Telegram bot |
| Network | Direct Ethernet cable, `192.168.50.0/24`, no internet on the lab link |

## Detection rules

Custom rules live in `configs/local_rules.xml`. Rule 100025 records each web login attempt quietly, and rule 100024 alerts after five matches from one source within two minutes. Rule order matters: parent rules must load before their children.

Automatic response is configured in `configs/ossec.conf`:

```xml
<active-response>
  <command>firewall-drop</command>
  <location>local</location>
  <rules_id>100010,100020</rules_id>
  <timeout>300</timeout>
</active-response>
```

The analyst address is allowlisted:

```xml
<white_list>192.168.50.10</white_list>
```

## Repository map

| Path | Contents |
|---|---|
| [`docs/architecture.md`](docs/architecture.md) | Machine table, firewall rules, flowchart |
| [`docs/diagrams.md`](docs/diagrams.md) | Architecture diagrams (PNG, draw.io, Mermaid) |
| [`docs/slides.md`](docs/slides.md) | Presentation and slide list |
| [`docs/setup-guide.md`](docs/setup-guide.md) | Build steps, in order |
| [`docs/incident-reports/`](docs/incident-reports/) | One report per attack, six in total |
| [`configs/`](configs/) | Scrubbed Wazuh config, custom rules, integration script |
| [`n8n/`](n8n/) | Exported n8n workflow (`SOC-Alert-Flow.json`) |
| [`scripts/`](scripts/) | Attack and verification scripts |
| [`troubleshooting/`](troubleshooting/) | Commands for checking each component, and recovery |

## Requirements

- VirtualBox 7.x with `virtualbox-dkms` on the analyst laptop
- Kali Linux (analyst and attacker)
- Ubuntu Server 26.04 (target)
- Wazuh 4.14.11 OVA (server)
- Docker, for n8n
- A Jira Cloud site and an API token
- A Telegram bot token and chat ID

Secrets are never stored in this repository. Tokens, chat IDs and session cookies are placeholders such as `YOUR_TOKEN` and `<SESSION>`.

## Limitations

- Web attacks are matched on the URL in the Apache access log. POST bodies are not logged, so a POST form payload would not be seen.
- Command injection and brute force are matched on the page they target, so the rule fires on any request to that page.
- Automatic blocking applies only to SSH brute force and SQL injection. Web rules alert without blocking.
- The attacker and analyst share one machine as a lab shortcut. A real SOC separates them.
- The web brute-force threshold depends on a chained rule and was debugged during the build. Its behaviour is documented in the report.
- Port scan detection is designed but not implemented.

## Future work

- Port scan detection (SOC-A3) from UFW logs
- Telegram approve-before-block
- AI-generated summaries in Jira tickets
- A web application firewall in front of the target

## Licence

MIT. See [`LICENSE`](LICENSE).
