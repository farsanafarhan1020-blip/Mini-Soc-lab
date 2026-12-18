# Setup guide

Use an isolated, authorized lab. Keep credentials and session cookies out of source control. The original Wazuh backups and n8n workflow export were not available, so the checked-in files in `configs/` and `n8n/` are placeholders rather than deployable server configuration.

## Build steps

1. **Kali network with `nmcli`:** configure the lab network interfaces for the analyst (`192.168.50.10`) and attacker (`192.168.50.40`) roles. Use `nmcli` to inspect and configure the intended connection; use `YOUR_WIFI` as a placeholder where a wireless SSID is required, and enter credentials interactively.
2. **Dell netplan and static IP:** configure the Dell Ubuntu Server at `192.168.50.20` using its intended interface and a `/24` prefix. Validate the netplan configuration before applying it.
3. **Apache and DVWA:** install Apache and deploy DVWA on the Dell host, keeping the vulnerable application reachable only on the isolated lab network.
4. **UFW rules:** set the default incoming policy to deny and allow TCP 22 and 80 from `192.168.50.0/24`. Preserve the analyst allowlist entry for `192.168.50.10`.
5. **VirtualBox and Wazuh OVA:** create the isolated VirtualBox lab network, import the Wazuh 4.14.11 OVA, and configure the Wazuh server at `192.168.50.30`.
6. **Agent install:** install and register the Wazuh agent on the Dell host, then verify that the manager receives agent events.
7. **Custom rules:** merge reviewed custom rules into the Wazuh configuration. Rule IDs reported for this project are listed in the [incident reports](incident-reports/); the checked-in XML files are placeholders, not original backups.
8. **Integration and active response:** configure the reviewed alert integration and active response in Wazuh. The intended firewall response drops `192.168.50.40` for 300 seconds. Test only in the isolated lab.
9. **n8n in Docker:** deploy n8n using Docker and expose the webhook service on port 5678 only as required by the lab. Store credentials in n8n's credential store; the checked-in workflow is a placeholder.
10. **Jira and Telegram:** configure Jira Cloud and the Telegram bot in n8n. Use `YOUR_EMAIL`, `YOUR_TOKEN`, and `YOUR_CHAT_ID` as placeholders in documentation; never store real credentials in files.

## GitHub publish steps

After confirming that the repository contains only reviewed, sanitized files:

1. Run the documented secret scan from the repository root.
2. Review `git status` and the staged diff before committing.
3. Configure the commit author to the account's GitHub no-reply address.
4. Commit the reviewed project files and push the intended branch to `origin`.
5. On GitHub, verify that the README and architecture PNG render, the Mermaid diagram renders, all six incident reports appear, and no credentials, cookies, or personal email addresses are present.
