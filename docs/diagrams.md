# Diagrams

![Mini SOC lab architecture](diagrams/architecture.png)

[Editable Draw.io source](diagrams/architecture.drawio)

## Mermaid version

```mermaid
flowchart LR
    subgraph Kali
        K40["Attacker .40"]
        K10["Analyst .10"]
        N["n8n :5678"]
    end
    subgraph Dell["Dell .20"]
        D["DVWA and Apache :80"]
        S["sshd :22"]
        A["Wazuh agent"]
        U["UFW"]
    end
    subgraph Wazuh["Wazuh server .30"]
        M["Manager"]
        H["Dashboard :443"]
    end
    subgraph External
        J["Jira Cloud"]
        T["Telegram"]
    end
    K40 --> S
    K40 --> D
    K10 --> D
    D --> A
    S --> A
    A --> M
    M --> N
    N --> J
    N --> T
    M -. "DROP .40 for 300 s" .-> U
```
