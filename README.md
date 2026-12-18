# Mini SOC Lab: Attack Detection and Incident Response

This project documents a contained Security Operations Center lab in which Kali-generated events are collected by a Dell Ubuntu Server running Apache, DVWA, and a Wazuh agent; Wazuh evaluates them and sends alerts to n8n for Jira Cloud and Telegram notification, with an active-response firewall block for the designated attacker. Results below are reported project values; original logs and source configuration backups were not available for independent verification.

![Mini SOC lab architecture](docs/diagrams/architecture.png)

## Results

| Attack | Rule | MITRE | Response | Detection time |
|---|---|---|---|---|
| SSH brute force | 100010 (SOC-A1) | T1110 | Ticket, Telegram, block | about 2.7 s |
| SQL injection | 100020 (SOC-A2) | T1190 | Ticket, Telegram, block | about 1.8 s |
| Reflected XSS | 100021 (SOC-W1) | T1059.007 | Ticket, Telegram | under 1 s |
| Command injection | 100022 (SOC-W2) | T1190 | Ticket, Telegram | under 1 s |
| File inclusion | 100023 (SOC-W3) | T1083 | Ticket, Telegram | not recorded |
| Web brute force | 100024 (SOC-W4) | T1110 | Ticket, Telegram after 5 attempts | not recorded |

## How it works

1. **Attack:** controlled events are generated from the Kali lab systems.
2. **Dell logs:** Apache/DVWA and sshd activity is collected by the Wazuh agent.
3. **Wazuh rule:** the manager matches events against the custom rules.
4. **n8n webhook:** Wazuh sends matching alerts to the n8n workflow.
5. **Jira and Telegram:** n8n creates a Jira ticket and sends a Telegram notification.
6. **Firewall block:** the SSH brute-force response adds a temporary firewall block for the attacker.

## Repository map

| Path | Contents |
|---|---|
| [docs/](docs/) | [Architecture](docs/architecture.md), [diagrams](docs/diagrams.md), [setup guide](docs/setup-guide.md), [presentation](docs/slides.md), and [incident reports](docs/incident-reports/) |
| [configs/](configs/) | Scrubbed configuration examples and the network interface example |
| [n8n/](n8n/) | Credential-free workflow placeholder |
| [scripts/](scripts/) | Non-executing test placeholders and firewall verification |
| [troubleshooting/](troubleshooting/) | [Offline and online troubleshooting references](troubleshooting/README.md) |

## Requirements

VirtualBox, Kali Linux, Ubuntu Server 26.04, Wazuh 4.14.11, n8n in Docker, Jira Cloud, and a Telegram bot.

## Limitations

The reported results were supplied for this project but have not been independently checked against original event logs. The original Wazuh backups, n8n export, and presentation source for the requested 12-slide deck were not available; corresponding configuration and workflow files remain clearly marked placeholders. The test scripts intentionally do not generate attack traffic. Supply reviewed, authorized lab artifacts before deploying or relying on these examples. Jira Cloud and Telegram require internet access; local dashboard, agent, DVWA, firewall, and rule tests can run offline when the lab network is available.
