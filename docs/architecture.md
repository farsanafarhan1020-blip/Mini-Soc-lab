# Architecture

## Machines and addresses

| Device | Role | Address | Interface | Notes |
|---|---|---|---|---|
| Kali laptop (ASUS, bare metal) | Analyst and attacker | 192.168.50.10 (analyst), 192.168.50.40 (attacker) | eth0, cable | Both addresses on one interface. Lab shortcut |
| Kali laptop | n8n workflow engine | 192.168.50.10:5678 | eth0 | Docker container |
| Dell laptop (Ubuntu Server 26.04.1) | Target: DVWA, Apache, SSH, Wazuh agent | 192.168.50.20 | enp1s0, cable | Static address via netplan |
| Wazuh server (VirtualBox VM on Kali) | SIEM and dashboard | 192.168.50.30 | eth0, bridged | Wazuh 4.14.11 |
| Jira Cloud | Ticket record | 1020far1020.atlassian.net | Internet | Project: SOC Alert Manager |
| Telegram | Notifications | api.telegram.org | Internet | Bot API |

## Ports

| Port | Protocol | Where | Purpose |
|---|---|---|---|
| 22 | TCP | Dell | SSH (target) |
| 80 | TCP | Dell | DVWA via Apache (target) |
| 1514 | TCP | Wazuh server | Agent events |
| 1515 | TCP | Wazuh server | Agent enrollment |
| 443 | TCP | Wazuh server | Dashboard |
| 5678 | TCP | Kali | n8n webhook |

## Firewall and access rules

| Location | Rule | Purpose |
|---|---|---|
| Dell, UFW | Default deny incoming, allow outgoing | Baseline |
| Dell, UFW | Allow 22 and 80 from 192.168.50.0/24 | Lab subnet only |
| Dell, iptables | DROP all from 192.168.50.40, 300 s | Added automatically by firewall-drop |
| Wazuh, ossec.conf | white_list 192.168.50.10 | Analyst can never be blocked |
| Kali, lab connection | Manual addresses, no gateway | Lab link has no internet route |

## Detection and response flow

```mermaid
flowchart LR
    subgraph Kali["Kali (ASUS)"]
        A40["Attacker 192.168.50.40"]
        A10["Analyst 192.168.50.10"]
        N8N["n8n (Docker :5678)"]
    end
    subgraph Dell["Dell (Ubuntu Server)"]
        DVWA["DVWA + Apache :80"]
        SSH["sshd :22"]
        AGENT["Wazuh agent"]
        UFW["UFW firewall"]
    end
    subgraph Wazuh["Wazuh server (VM)"]
        MGR["Manager and rules"]
        DASH["Dashboard :443"]
    end
    subgraph Ext["External"]
        JIRA["Jira Cloud"]
        TG["Telegram"]
    end

    A40 -- "SSH brute force" --> SSH
    A40 -- "SQLi, XSS, cmd, LFI, brute" --> DVWA
    A10 -- "browser or curl tests" --> DVWA
    DVWA -- "access.log" --> AGENT
    SSH -- "journald" --> AGENT
    AGENT -- "events :1514" --> MGR
    MGR -- "webhook :5678" --> N8N
    N8N --> JIRA
    N8N --> TG
    MGR -- "firewall-drop" --> UFW
    UFW -. "DROP 192.168.50.40 (300 s)" .-> A40
```

## Response sequence

1. An attack reaches the Dell over SSH (22) or HTTP (80).
2. The Wazuh agent forwards the log line to the manager on 1514.
3. A custom rule matches and raises an alert.
4. The manager posts the alert to the n8n webhook.
5. n8n creates the Jira ticket and sends the Telegram message.
6. For rules 100010 and 100020, the manager runs firewall-drop on the Dell.
7. The analyst address stays reachable through the allowlist.
