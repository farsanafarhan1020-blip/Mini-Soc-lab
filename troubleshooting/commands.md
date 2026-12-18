# Troubleshooting Commands

Run each command where the heading says. Expected results are what a working lab shows. "Offline OK" means the command works without internet.

Placeholders: `YOUR_TOKEN`, `YOUR_EMAIL`, `YOUR_CHAT_ID`, `<SESSION>`. Replace them locally. Never commit real values.

---

## 1. Network (run on Kali)

| Check | Command | Expected | Offline OK |
|---|---|---|---|
| Interfaces and addresses | `ip -br a` | `eth0` shows `192.168.50.10/24` and `192.168.50.40/24` | Yes |
| Connection state | `nmcli device status` | `eth0` connected, `wlan0` connected or disconnected | Yes |
| Reach the Dell | `ping -c 3 192.168.50.20` | 3 replies, 0% loss | Yes |
| Reach the Wazuh server | `ping -c 3 192.168.50.30` | 3 replies, 0% loss | Yes |
| Internet via Wi-Fi | `ping -c 3 8.8.8.8` | 3 replies | No |
| Forwarding for the Dell's temporary internet | `cat /proc/sys/net/ipv4/ip_forward` | `1` (only needed during installs) | Yes |
| NAT rule present | `sudo iptables -t nat -S POSTROUTING` | `MASQUERADE` for `192.168.50.0/24` | Yes |

Multiple addresses on one interface are normal here. Both `.10` and `.40` are on `eth0`.

---

## 2. Dell target: network and services (run on the Dell)

| Check | Command | Expected | Offline OK |
|---|---|---|---|
| Static address | `ip -br a` | `enp1s0` shows `192.168.50.20/24` | Yes |
| Routes and DNS | `ip route` | `default via 192.168.50.10` while installs need it, otherwise absent | Yes |
| Netplan effective config | `sudo netplan get` | Matches the static address | Yes |
| Reach the analyst | `ping -c 3 192.168.50.10` | 3 replies | Yes |
| Firewall status | `sudo ufw status verbose` | Default deny incoming. Allow 22 and 80 from `192.168.50.0/24` | Yes |
| Listening ports | `sudo ss -tlnp` | `:22` sshd, `:80` apache2, `:3306` mariadb on `127.0.0.1` only | Yes |
| Apache running | `sudo systemctl status apache2 --no-pager` | `active (running)` | Yes |
| SSH running | `sudo systemctl status ssh --no-pager` | `active (running)` | Yes |
| DVWA responds | `curl -I http://192.168.50.20/DVWA/login.php` | `HTTP/1.1 200 OK` or a redirect | Yes |
| Recent web requests | `sudo tail -n 5 /var/log/apache2/access.log` | Lines with the source IP and the path you tested | Yes |
| Recent SSH events | `sudo journalctl -n 20 --no-pager` | Lines like `Invalid user wronguser from 192.168.50.40` after a test | Yes |

Ubuntu 26.04 logs SSH events to `journald`, not `/var/log/auth.log`. Use `journalctl` for SSH checks.

---

## 3. Dell firewall and containment (run on the Dell)

| Check | Command | Expected | Offline OK |
|---|---|---|---|
| Block present | `sudo iptables -L INPUT -n --line-numbers` | A `DROP` line for `192.168.50.40` during the 300 s window | Yes |
| Block for attacker only | `sudo iptables -L INPUT -n \| grep 192.168.50.40` | `DROP all -- 192.168.50.40 0.0.0.0/0` | Yes |
| Analyst not blocked | `sudo iptables -L INPUT -n \| grep 192.168.50.10` | No DROP line for `.10` | Yes |
| Wazuh agent running | `sudo systemctl status wazuh-agent --no-pager` | `active (running)` | Yes |
| Agent reads Apache log | `sudo grep "access.log" /var/ossec/logs/ossec.log \| tail -n 3` | `Analyzing file: '/var/log/apache2/access.log'` | Yes |
| Agent connected to server | `sudo grep -i "unable to connect\|error" /var/ossec/logs/ossec.log \| tail -n 5` | No recent connection errors | Yes |

Commands that use `\|` must be typed exactly as shown, with a backslash before each pipe, if you run them in a shell that expands it.

---

## 4. Wazuh server (run on the Wazuh VM)

| Check | Command | Expected | Offline OK |
|---|---|---|---|
| Address | `ip -br a` | `eth0` shows `192.168.50.30/24` | Yes |
| Services | `sudo systemctl status wazuh-manager wazuh-indexer wazuh-dashboard --no-pager` | All `active (running)` | Yes |
| Agent list | `sudo /var/ossec/bin/agent_control -l` | `Ubuntu-server` with status `Active` | Yes |
| Manager errors | `sudo grep -i error /var/ossec/logs/ossec.log \| tail -n 5` | No rule or config errors | Yes |
| Integration loaded | `sudo grep -i "integrat\|custom-n8n" /var/ossec/logs/ossec.log \| tail -n 5` | `Enabling integration for 'custom-n8n'` | Yes |
| Dashboard reachable | Open `https://192.168.50.30` in Kali's browser | Login page (accept the self-signed certificate) | Yes |

---

## 5. Rules (run on the Wazuh server)

| Check | Command | Expected | Offline OK |
|---|---|---|---|
| Rule test | `sudo /var/ossec/bin/wazuh-logtest` | Paste one log line. Phase 3 shows the matching rule ID | Yes |
| Parent before child | `sudo grep -n 'id="100025"\|id="100024"' /var/ossec/etc/rules/local_rules.xml` | Line for 100025 is lower than 100024 | Yes |
| Group balance | `sudo grep -c '<group' /var/ossec/etc/rules/local_rules.xml` and `sudo grep -c '</group>' /var/ossec/etc/rules/local_rules.xml` | Both counts are equal | Yes |
| Single config root | `sudo grep -n '<ossec_config>\|</ossec_config>' /var/ossec/etc/ossec.conf` | One opening and one closing tag | Yes |
| Allowlist present | `sudo grep -n '192.168.50.10' /var/ossec/etc/ossec.conf` | `<white_list>192.168.50.10</white_list>` in the global section | Yes |
| Active response | `sudo grep -n 'rules_id' /var/ossec/etc/ossec.conf` | `100010,100020` | Yes |
| Alert count for threshold rule | `sudo grep -c '"id":"100024"' /var/ossec/logs/alerts/alerts.json` | Rises by 1 per five-attempt burst | Yes |
| Alert count for block events | `sudo grep -c '"id":"651"' /var/ossec/logs/alerts/alerts.json` | Rises after each automatic block | Yes |

Paste this line into `wazuh-logtest` to test the SQL injection rule:

```
192.168.50.40 - - [17/Dec/2026:09:53:39 +0000] "GET /DVWA/vulnerabilities/sqli/?id=1%27+OR+%271%27%3D%271&Submit=Submit HTTP/1.1" 200 5257 "-" "curl/8.23.0"
```

Paste this line to test the SSH rule:

```
Dec 17 12:48:30 mfxserver sshd-session[7092]: Invalid user wronguser from 192.168.50.40 port 44737
```

---

## 6. Alerts in the dashboard (Wazuh web UI)

| Check | Search | Expected | Offline OK |
|---|---|---|---|
| All custom rules | `rule.id >= 100010 and rule.id <= 100025` | Each attack shows its rule ID | Yes |
| Block events | `rule.id: 651` | `Host Blocked by firewall-drop Active Response` | Yes |
| Attacks from one IP | `data.srcip: "192.168.50.40"` | Events from the attacker | Yes |
| Web attacks only | `rule.groups: web and rule.groups: attack` | XSS, command, file inclusion alerts | Yes |

Dashboard times display in local time. Alert JSON stores UTC.

---

## 7. n8n and notifications (run on Kali)

| Check | Command | Expected | Offline OK |
|---|---|---|---|
| Container running | `docker ps --filter name=n8n` | `n8n` with status `Up` | Yes |
| Recent container logs | `docker logs n8n --tail 50` | No repeated error lines | Yes |
| Restart container | `docker restart n8n` | Container returns to `Up` | Yes |
| Port listening | `ss -tlnp \| grep 5678` | Port 5678 listening | Yes |
| Webhook reachable from the Wazuh VM | From the Wazuh VM: `curl -s -o /dev/null -w "%{http_code}\n" -X POST http://192.168.50.10:5678/webhook/wazuh-alert -H "Content-Type: application/json" -d '{}'` | `200` when the workflow is published | Yes |
| Telegram reachable | `curl -s "https://api.telegram.org/botYOUR_TOKEN/getMe"` | JSON with `"ok":true` | No |
| Jira reachable | `curl -s -u "YOUR_EMAIL:YOUR_TOKEN" "https://1020far1020.atlassian.net/rest/api/3/myself" \| head -c 200` | Your display name in the JSON | No |

Telegram and Jira checks require internet and a valid token. If `getMe` returns `"ok":false`, the bot token is wrong or was revoked.

---

## 8. Git and GitHub (run on Kali, in the repository folder)

| Check | Command | Expected | Offline OK |
|---|---|---|---|
| Working tree status | `git status` | Lists only the files you intended to add | Yes |
| Remote configured | `git remote -v` | `origin` points to `github.com/YOUR_USERNAME/mini-soc-lab` | Yes |
| Recent commits | `git log --oneline -n 5` | Your commit messages | Yes |
| Secret scan | `grep -rnE "ATATT\|[0-9]{8,}:[A-Za-z0-9_-]{30,}\|PHPSESSID=[a-f0-9]{16,}\|@gmail.com" . \|\| echo clean` | `clean` | Yes |

If the secret scan finds a match, replace the value with a placeholder before committing. Then run the scan again.

---

## 9. Recovery

Restore the Wazuh files from the `.final` backups made after the last working test:

```
sudo cp /var/ossec/etc/ossec.conf.final /var/ossec/etc/ossec.conf
sudo cp /var/ossec/etc/rules/local_rules.xml.final /var/ossec/etc/rules/local_rules.xml
sudo systemctl restart wazuh-manager
sudo systemctl status wazuh-manager --no-pager
```

Remove a stuck block for the attacker address:

```
sudo iptables -D INPUT -s 192.168.50.40 -j DROP
```

Restart the agent if it stops reporting:

```
sudo systemctl restart wazuh-agent
```
