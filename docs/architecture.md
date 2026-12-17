# Architecture

## Machines and services

| Name | OS | IPs | Ports |
| --- | --- | --- | --- |
| Kali test machine | Kali (version not provided) | Not provided | Not provided |
| Dell / web target | Ubuntu Server (version and role mapping not fully provided) | Not provided; `192.168.50.30` is an example interface address only | Not provided |
| Wazuh server | Not provided | Not provided | Not provided |
| n8n, Jira Cloud, Telegram | Host OS not provided | Cloud/service addresses not provided | Not provided |

## Firewall rules

The exact UFW, iptables, and forwarding/NAT rules were not supplied. The requested verification checks for `192.168.50.40` in the Dell INPUT chain and tests reachability to `192.168.50.10`. Do not treat those checks as a complete firewall policy.

## Allowlist

No allowlist entries or CIDRs were provided. Populate this section from the reviewed lab configuration before relying on network restrictions.

## Detection and response path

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
