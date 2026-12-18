# Troubleshooting commands

| Problem | Command | Expected result | Offline OK? |
| --- | --- | --- | --- |
| Network interfaces | `ip -br a` | Interfaces and assigned addresses are listed. | Yes |
| Network route | `ip route` | Configured routes are listed. | Yes |
| NetworkManager | `nmcli device status` | Device state is shown. | Yes |
| Wi-Fi radio | `nmcli radio wifi on` | Wi-Fi radio is enabled if supported. | Yes |
| Lab reachability | `ping -c 3 192.168.50.20` | Replies if the host is up and reachable. | Yes |
| Lab reachability | `ping -c 3 192.168.50.30` | Replies if the host is up and reachable. | Yes |
| Forwarding (Kali) | `cat /proc/sys/net/ipv4/ip_forward` | Prints `1` when forwarding is enabled. | Yes |
| NAT (Kali) | `sudo iptables -t nat -S POSTROUTING` | Prints POSTROUTING rules. | Yes |
| Dell firewall | `sudo ufw status verbose` | Displays UFW state and configured rules. | Yes |
| Dell netplan | `sudo netplan get` | Displays the merged netplan configuration. | Yes |
| Dell Apache | `sudo systemctl status apache2 --no-pager` | Shows whether Apache is active. | Yes |
| Dell Wazuh agent | `sudo systemctl status wazuh-agent --no-pager` | Shows whether the agent is active. | Yes |
| Agent log collection | `sudo grep "access.log" /var/ossec/logs/ossec.log \| tail -n 3` | Shows recent access-log collection messages, if present. | Yes |
| Dell firewall block | `sudo iptables -L INPUT -n \| grep 192.168.50.40` | Shows matching INPUT-chain entries, if configured. | Yes |
| Wazuh manager | `sudo systemctl status wazuh-manager --no-pager` | Shows whether the manager is active. | Yes |
| Wazuh errors | `sudo grep -i "error" /var/ossec/logs/ossec.log \| tail -n 5` | Shows the latest matching log lines, if any. | Yes |
| Wazuh rule test | `sudo /var/ossec/bin/wazuh-logtest` | Starts the interactive log test utility. | Yes |
| Wazuh agents | `sudo /var/ossec/bin/agent_control -l` | Lists registered agents and status. | Yes |
| Rule order check | `sudo grep -nE 'id="10001[0-9]"|id="10002[0-4]"' /var/ossec/etc/rules/local_rules.xml` | Lists the custom rule IDs and their file order, if present. | Yes |
| Alert count | `sudo grep -c '"id":"100024"' /var/ossec/logs/alerts/alerts.json` | Prints the number of matching alerts. | Yes |
| n8n containers | `docker ps` | Lists running containers. | Yes |
| n8n logs | `docker logs n8n --tail 50` | Shows recent n8n container logs. | Yes |
| n8n restart | `docker restart n8n` | Restarts the n8n container if it exists. | Yes |
| Telegram webhook | `curl -s "https://api.telegram.org/botYOUR_TOKEN/getWebhookInfo"` | Returns webhook information when online and configured. | No |
| Jira connectivity | `curl -sS -u "YOUR_EMAIL:YOUR_TOKEN" "https://YOUR_SITE.atlassian.net/rest/api/3/myself" \| head -c 200` | Returns a short account response when online and credentials are valid. | No |
| Git state | `git status` | Shows working-tree state. | Yes |
| Git remotes | `git remote -v` | Lists configured remotes. | Yes |
| Git history | `git log --oneline -n 5` | Shows the five latest commits, if present. | Yes |
| Secret scan | `grep -rnE 'AT''ATT\|[0-9]{8,}:[A-Za-z0-9_-]{30,}\|PHPSESSID=[a-f0-9]{16,}\|[@]gmail[.]com' --exclude-dir=.git . \|\| echo clean` | Prints matching lines, or `clean` if no match is found. | Yes |

## Recovery

Restore the reviewed server backups and restart the manager:

```sh
sudo cp /var/ossec/etc/ossec.conf.final /var/ossec/etc/ossec.conf
sudo cp /var/ossec/etc/rules/local_rules.xml.final /var/ossec/etc/rules/local_rules.xml
sudo systemctl restart wazuh-manager
```

Confirm the backup files exist and are the intended versions before restoring them.
