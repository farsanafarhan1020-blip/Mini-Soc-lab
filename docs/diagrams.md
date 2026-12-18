# Diagrams

## Architecture (vector)

The full architecture diagram is stored as an SVG, which stays sharp at any size.

![Mini SOC lab architecture](diagrams/mini-soc-lab-architecture.svg)

Source file: [`diagrams/mini-soc-lab-architecture.svg`](diagrams/mini-soc-lab-architecture.svg)

## Draw.io source

Editable version: [`diagrams/architecture.drawio`](diagrams/architecture.drawio). Open it at app.diagrams.net.

## Flow (Mermaid, renders on GitHub)

```mermaid
flowchart LR
    Attack["Attack from .40 or .10"] --> Logs["Dell logs: journald and Apache"]
    Logs --> Agent["Wazuh agent"]
    Agent --> Rule["Wazuh custom rule"]
    Rule --> Hook["Webhook to n8n :5678"]
    Hook --> Jira["Jira ticket"]
    Hook --> Telegram["Telegram message"]
    Rule -->|"rules 100010, 100020"| Block["firewall-drop on Dell, 300 s"]
```

## Legend

| Colour in the SVG | Meaning |
|---|---|
| Red arrows | Attack traffic |
| Blue arrows | Log forwarding to the manager (TCP 1514) |
| Purple arrow | Webhook to n8n (TCP 5678) |
| Cyan arrows | Jira and Telegram notifications |
| Orange arrow | Automatic block (firewall-drop) |
| Green dashed arrow | Analyst dashboard access (HTTPS 443) |
