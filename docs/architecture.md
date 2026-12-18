# Mini SOC Lab: Architecture

## Machines and IP plan

| Device | Role | Address | Interface |
|---|---|---|---|
| ASUS, Kali (bare metal) | Analyst (`.10`) and attacker (`.40`) | 192.168.50.10, 192.168.50.40 | eth0 (cable) |
| ASUS, Kali (bare metal) | n8n in Docker | 192.168.50.10:5678 | eth0 |
| Dell, Ubuntu Server | Target: DVWA, Apache, Wazuh agent | 192.168.50.20 | enp1s0 |
| Wazuh server (VM on Kali) | SIEM and dashboard | 192.168.50.30 | eth0 |
| Jira Cloud | Ticket record (SOC Alert Manager) | 1020far1020.atlassian.net | internet |
| Telegram | Notification | api.telegram.org | internet |

The lab runs on a direct Ethernet cable (192.168.50.0/24). The Dell and the Wazuh server have no route to the internet. Kali keeps its Wi-Fi for Jira and Telegram.

## Architecture

```mermaid
flowchart LR
    subgraph Attacker_Analyst["Kali (ASUS)"]
        A40["Attacker 192.168.50.40"]
        A10["Analyst 192.168.50.10"]
        N8N["n8n (Docker :5678)"]
    end
    subgraph Target["Dell (Ubuntu Server)"]
        DVWA["DVWA + Apache :80"]
        SSH["sshd :22"]
        AGENT["Wazuh agent"]
        UFW["UFW firewall"]
    end
    subgraph SIEM["Wazuh server (VM)"]
        MGR["Wazuh manager and rules"]
        DASH["Dashboard :443"]
    end
    subgraph Notify["External"]
        JIRA["Jira Cloud"]
        TG["Telegram"]
    end

    A40 -- "SSH brute force, SQLi" --> SSH
    A40 -- "web attacks" --> DVWA
    A10 -- "browser or curl tests" --> DVWA
    DVWA -- "access.log" --> AGENT
    SSH -- "auth log" --> AGENT
    AGENT -- "events :1514" --> MGR
    MGR -- "alert webhook" --> N8N
    N8N --> JIRA
    N8N --> TG
    MGR -- "active response" --> UFW
    UFW -. "DROP 192.168.50.40 (300 s)" .-> A40
```

## Detection and response flow

1. Attack reaches the Dell (SSH or Apache).
2. The Wazuh agent forwards the log line to the manager.
3. A rule matches (100010, 100020 to 100024).
4. The manager sends the alert to the n8n webhook.
5. n8n creates the Jira ticket and sends the Telegram message.
6. For 100010 and 100020, the manager runs `firewall-drop` on the Dell, blocking `.40` for 300 seconds.
7. The analyst address `.10` stays on the allowlist and remains reachable.

## Zones and firewall rules

- **Dell (UFW):** default deny incoming. Allow 22 and 80 from 192.168.50.0/24 only. Cockpit disabled.
- **Wazuh agent:** outbound to 192.168.50.30 on ports 1514 and 1515.
- **Allowlist:** 192.168.50.10 in `ossec.conf` (`<white_list>`), so the analyst cannot be blocked.
- **Active response:** `firewall-drop`, location `local`, rules 100010 and 100020, timeout 300 s.
