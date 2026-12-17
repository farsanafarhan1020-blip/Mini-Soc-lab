# Diagrams

![Mini SOC lab architecture](diagrams/architecture.png)

[Draw.io source](diagrams/architecture.drawio)

Diagram key: 1 lab event, 2 Wazuh agent, 3 Wazuh manager/rules, 4 n8n, 5 Jira Cloud, 6 Telegram, 7 active response and verification.

## Mermaid version

```mermaid
flowchart LR
    E[Lab event] --> A[Wazuh agent]
    A --> M[Wazuh manager and rules]
    M -->|Alert| N[n8n workflow]
    N --> J[Jira Cloud]
    N --> T[Telegram]
    M --> R[Active response]
    R --> V[Verify lab block]
```
