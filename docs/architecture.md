# Architecture

## Machines and services

| Machine/service | Role | Address / port |
|---|---|---|
| Kali Linux | Analyst | `192.168.50.10` |
| Kali Linux | Attacker | `192.168.50.40` |
| Dell Ubuntu Server | DVWA and Apache, sshd, Wazuh agent, UFW | `192.168.50.20`; HTTP 80, SSH 22 |
| Wazuh server | Manager and dashboard | `192.168.50.30`; dashboard HTTPS 443 |
| n8n | Webhook workflow | Port 5678 |
| Jira Cloud | Ticketing | External service |
| Telegram | Notifications | External service |

## Firewall policy

- UFW default policy: deny incoming traffic.
- Allow TCP ports 22 and 80 from `192.168.50.0/24`.
- Wazuh active response adds a temporary firewall drop for `192.168.50.40` for 300 seconds.
- Keep `192.168.50.10` on the approved analyst allowlist.

## Event and response flow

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

The original server configuration and workflow export were not available. The checked-in files are placeholders and must not be treated as deployed policy or credentials.
