# Troubleshooting

This folder explains how to check each part of the lab and recover it if something breaks. Every command is in [`commands.md`](commands.md), with the expected result and whether it works without internet.

## Start here

Work in this order. Each step depends on the one before it.

1. **Network:** can each machine reach the others on the cable?
2. **Target services:** are Apache and SSH running on the Dell?
3. **Agent:** is the Wazuh agent connected, and is it reading the logs?
4. **Manager:** are the Wazuh services running, and do the rules load?
5. **Notification:** is n8n running, and can it reach Jira and Telegram?
6. **Containment:** does the firewall block the attacker and spare the analyst?

## Offline or online?

Some checks need internet. Plan your session around this.

| Works offline | Needs internet |
|---|---|
| Lab network (`192.168.50.0/24`) | Jira Cloud API |
| Wazuh dashboard and alerts | Telegram Bot API |
| Wazuh agent and rule tests (`wazuh-logtest`) | n8n reaching Jira and Telegram |
| DVWA, Apache, SSH on the Dell | Downloading packages on the Dell |
| UFW and iptables rules | Git push to GitHub |
| n8n container running locally | |

The lab link needs no internet. Kali's Wi-Fi is the only internet connection, and it is needed only for Jira, Telegram, and GitHub.

To turn Wi-Fi off and on from Kali:

```
nmcli radio wifi off
nmcli radio wifi on
```

## The four things that break most often

1. **Wazuh rule not firing.** Check that the rule order is correct (parent before child) and that the manager restarted without errors. See the "Rules" section in `commands.md`.
2. **Ticket or message missing.** Check the n8n container and that the workflow is published. Then check the integration in `ossec.conf`.
3. **Block not applied.** Check the Wazuh integration and active response, then the iptables rule on the Dell.
4. **Analyst locked out.** Check the iptables rules for `192.168.50.10`, and confirm it is on the allowlist.

## Recovery

If the Wazuh config is broken and the manager will not start, restore the saved backups. The `.final` copies were made after the last working test.

```
sudo cp /var/ossec/etc/ossec.conf.final /var/ossec/etc/ossec.conf
sudo cp /var/ossec/etc/rules/local_rules.xml.final /var/ossec/etc/rules/local_rules.xml
sudo systemctl restart wazuh-manager
sudo systemctl status wazuh-manager --no-pager
```

If the Dell loses its address, reapply the netplan file with `sudo netplan try`. Press Enter within 120 seconds to keep the change, or it reverts automatically.

If the Dell blocks you from SSH, use the Dell's keyboard and run `sudo ufw allow from 192.168.50.0/24 to any port 22 proto tcp`, then remove the block with `sudo iptables -D INPUT -s 192.168.50.40 -j DROP` if needed.

## Before you publish

Run the secret scan in `commands.md` before every commit. Never paste a token, session cookie, or personal email into a file or a chat.
