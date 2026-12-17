# Mini SOC Lab

A finished-student-project repository for documenting a contained security operations lab using Kali, Ubuntu Server, Wazuh 4.14, n8n, Jira Cloud, and a Telegram bot. Original server configuration, exported workflow, measured timings, and presentation assets were not supplied, so those items are clearly marked as unavailable rather than reconstructed or presented as real evidence.

![Mini SOC lab architecture](docs/diagrams/architecture.png)

Diagram key: 1 lab event, 2 Wazuh agent, 3 Wazuh manager/rules, 4 n8n, 5 Jira Cloud, 6 Telegram, 7 active response and verification.

## Results

| Detection | Detection time |
| --- | --- |
| SSH brute force | Not provided |
| SQL injection | Not provided |
| Reflected XSS | Not provided |
| Command injection | Not provided |
| File inclusion | Not provided |
| Web brute force | Not provided |

## How it works

1. A lab event is generated in an isolated environment.
2. The Wazuh agent forwards relevant events to the Wazuh manager.
3. Wazuh rules evaluate the events and create alerts.
4. The intended response path uses n8n to coordinate Jira Cloud and Telegram notifications.
5. Active response and network blocking are verified in the lab. Exact rules and integration settings were not supplied.

## Repository map

| Path | Contents |
| --- | --- |
| [docs/](docs/) | Architecture, diagrams, setup notes, presentation, incident reports |
| [configs/](configs/) | Scrubbed configuration placeholders and network example |
| [n8n/](n8n/) | Credential-free workflow export placeholder |
| [scripts/](scripts/) | Safe test stubs and block/reachability checks |
| [troubleshooting/](troubleshooting/) | Offline and online troubleshooting references |

## Requirements

VirtualBox, Kali, Ubuntu Server, Wazuh 4.14, n8n, Jira Cloud, and a Telegram bot.

## Limitations

The provided project details do not include measured timings, actual rule or MITRE IDs, attacker/target addresses, original Wazuh files, the n8n export, the diagram source, or presentation content. These are marked `Not provided`. Test attack scripts are intentionally non-executing; use only the original, authorized lab procedures in an isolated environment. The sample address `192.168.50.30` is only the requested interface example, not a confirmed machine assignment. Jira and Telegram require internet access; the local monitoring and network checks can work offline.
