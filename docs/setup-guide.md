# Setup Guide

Build the lab in this order. Replace every placeholder with your own value and never commit real secrets.

Placeholders: `YOUR_TOKEN`, `YOUR_EMAIL`, `YOUR_CHAT_ID`, `<SESSION>`, `YOUR_WIFI`.

---

## Part A: Kali (analyst and attacker)

Create the lab connection with both analyst and attacker addresses. No gateway, so the lab link has no internet route.

```bash
ip -br a                                   # find the cable interface name, usually eth0
sudo nmcli con add type ethernet ifname eth0 con-name lab \
  ipv4.method manual ipv4.addresses "192.168.50.10/24,192.168.50.40/24" \
  ipv4.never-default yes ipv6.method ignore
sudo nmcli con up lab
```

Check both addresses are on `eth0`:

```bash
ip -br a
```

Kali keeps Wi-Fi for internet. Only Jira, Telegram, and GitHub need it.

---

## Part B: Dell (target)

**B1. Install Ubuntu Server 26.04 LTS** with OpenSSH enabled. Hostname can be anything. Create user `farhan` (or your own name).

**B2. Static address.** Edit the netplan file (name varies, list it first):

```bash
ls /etc/netplan
sudo nano /etc/netplan/FILE.yaml
```

```yaml
network:
  version: 2
  ethernets:
    enp1s0:
      dhcp4: false
      addresses:
        - 192.168.50.20/24
```

Apply safely. Press Enter within 120 seconds to keep the change:

```bash
sudo netplan try
ip -br a
```

**B3. Temporary internet for installs.** Only while installing packages:

```bash
sudo ip route add default via 192.168.50.10
echo "nameserver 8.8.8.8" | sudo tee /etc/resolv.conf
ping -c 3 8.8.8.8
```

Remove the route when installs finish: `sudo ip route del default via 192.168.50.10`.

**B4. Web stack and DVWA:**

```bash
sudo apt update
sudo apt install -y apache2 mariadb-server php php-mysql php-gd php-curl git
cd /var/www/html
sudo git clone https://github.com/digininja/DVWA.git
sudo cp DVWA/config/config.inc.php.dist DVWA/config/config.inc.php
sudo mariadb
```

In the MariaDB prompt, create the database and user with your own password:

```sql
CREATE DATABASE dvwa;
CREATE USER 'dvwa'@'localhost' IDENTIFIED BY 'YOUR_DB_PASSWORD';
GRANT ALL PRIVILEGES ON dvwa.* TO 'dvwa'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

Edit DVWA's config and set the database user, password, name, and the default security level to `low`:

```bash
sudo nano /var/www/html/DVWA/config/config.inc.php
sudo chown -R www-data:www-data /var/www/html/DVWA
sudo systemctl restart apache2
```

Open `http://192.168.50.20/DVWA/setup.php` from Kali, click **Create / Reset Database**, and log in with the default `admin` / `password`. Confirm DVWA Security is **Low**.

**B5. Firewall (UFW):**

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.50.0/24 to any port 22 proto tcp
sudo ufw allow from 192.168.50.0/24 to any port 80 proto tcp
sudo ufw logging medium
sudo ufw enable
sudo ufw status verbose
```

**B6. Turn off extras:**

```bash
sudo systemctl disable --now cockpit.socket
```

---

## Part C: Wazuh server (VirtualBox VM on Kali)

**C1. Install VirtualBox and its kernel driver:**

```bash
sudo apt install -y virtualbox virtualbox-dkms
sudo /sbin/vboxconfig
sudo modprobe vboxdrv
lsmod | grep vbox
```

If Secure Boot is enabled, disable it in BIOS, or the driver will not load.

**C2. Import the Wazuh OVA.** Download the Wazuh 4.14.11 OVA from the official quickstart page and verify its checksum. In VirtualBox, import it, then set:

- Memory: 6144 MB
- CPUs: 2
- Network Adapter 1: Bridged Adapter, on the cable interface (`eth0`)

**C3. Static address inside the VM.** The appliance uses classic network scripts, not netplan:

```bash
sudo nano /etc/sysconfig/network-scripts/ifcfg-eth0
```

```
DEVICE=eth0
NAME=eth0
TYPE=Ethernet
ONBOOT=yes
BOOTPROTO=none
IPADDR=192.168.50.30
NETMASK=255.255.255.0
```

No `GATEWAY` line. Apply and check:

```bash
sudo systemctl restart network
ip -br a
```

**C4. Confirm the services:**

```bash
sudo systemctl status wazuh-manager wazuh-indexer wazuh-dashboard --no-pager
```

Open `https://192.168.50.30` from Kali and accept the self-signed certificate. Change the default dashboard password. The reserved `admin` account must be changed on the server with the Wazuh password tool, not in the dashboard.

---

## Part D: Wazuh agent on the Dell

Get the install command from the dashboard under **Agents, Deploy new agent**: Linux, DEB, server address `192.168.50.30`, agent name `Ubuntu-server`. Run it on the Dell, which needs internet for the download (see B3). Then:

```bash
sudo systemctl enable --now wazuh-agent
sudo systemctl status wazuh-agent --no-pager
```

Allow the agent ports on the Dell firewall:

```bash
sudo ufw allow from 192.168.50.30 to any port 1514 proto tcp
sudo ufw allow from 192.168.50.30 to any port 1515 proto tcp
```

Add the log sources to `/var/ossec/etc/ossec.conf` on the Dell, inside the single `<ossec_config>` block, before its closing tag:

```xml
<localfile>
  <log_format>apache</log_format>
  <location>/var/log/apache2/access.log</location>
</localfile>
```

The SSH log is read from `journald` by the default configuration. Confirm the agent reads both:

```bash
sudo systemctl restart wazuh-agent
sudo grep "access.log" /var/ossec/logs/ossec.log | tail -n 3
```

---

## Part E: Detection rules (Wazuh server)

Edit `/var/ossec/etc/rules/local_rules.xml`. Parent rules must come before their children. The final order is: 100010 group, 100020 group, 100021 to 100023 group, 100025 group, then 100024 group.

The full rule set is in `configs/local_rules.xml`. Check it loads:

```bash
sudo grep -n 'id="100025"\|id="100024"' /var/ossec/etc/rules/local_rules.xml
sudo grep -c '<group' /var/ossec/etc/rules/local_rules.xml
sudo grep -c '</group>' /var/ossec/etc/rules/local_rules.xml
sudo systemctl restart wazuh-manager
sudo grep -i "not found\|invalid\|error" /var/ossec/logs/ossec.log | tail -n 5
```

The two group counts must match. Rule 100025 must have a lower line number than 100024. The log must show no "not found" warnings.

Test a line with the rule tester:

```bash
sudo /var/ossec/bin/wazuh-logtest
```

Paste an SSH line from the Dell and check Phase 3 shows rule 100010 (after five matches) or 5710 (each attempt).

---

## Part F: Response and integration (Wazuh server)

**F1. Allowlist the analyst.** In `/var/ossec/etc/ossec.conf`, in the global block:

```xml
<white_list>192.168.50.10</white_list>
```

**F2. Automatic block.** In the same file, before `</ossec_config>`:

```xml
<active-response>
  <command>firewall-drop</command>
  <location>local</location>
  <rules_id>100010,100020</rules_id>
  <timeout>300</timeout>
</active-response>
```

**F3. Webhook to n8n:**

```xml
<integration>
  <name>custom-n8n</name>
  <hook_url>http://192.168.50.10:5678/webhook/wazuh-alert</hook_url>
  <rule_id>100010,100020,100021,100022,100023,100024</rule_id>
  <alert_format>json</alert_format>
</integration>
```

**F4. Integration script** at `/var/ossec/integrations/custom-n8n`. The file is in `configs/custom-n8n`. Set ownership and permissions:

```bash
sudo chown root:wazuh /var/ossec/integrations/custom-n8n
sudo chmod 750 /var/ossec/integrations/custom-n8n
```

Check the file has exactly one `<ossec_config>` root, then restart and confirm:

```bash
sudo grep -n '<ossec_config>\|</ossec_config>' /var/ossec/etc/ossec.conf
sudo systemctl restart wazuh-manager
sudo grep -i "custom-n8n" /var/ossec/logs/ossec.log | tail -n 3
```

---

## Part G: n8n on Kali

Run n8n in Docker on port 5678:

```bash
sudo apt install -y docker.io
sudo systemctl enable --now docker
sudo docker run -d --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n \
  --restart unless-stopped n8nio/n8n
```

Open `http://localhost:5678` in Kali's browser, create the owner account, and build the workflow **SOC Alert Flow**:

1. **Webhook** node: method POST, path `wazuh-alert`.
2. **Jira Software Cloud**, action Create an issue. Domain `https://1020far1020.atlassian.net`, project **SOC Alert Manager**, type Task. Summary:
   ```
   [Level {{ $('Webhook').item.json.body.rule.level }}] {{ $('Webhook').item.json.body.rule.description }} from {{ $('Webhook').item.json.body.data.srcip }}
   ```
3. **Telegram**, action Send a text message. Text:
   ```
   🚨 Level {{ $('Webhook').item.json.body.rule.level }} alert: {{ $('Webhook').item.json.body.rule.description }}
   Attacker: {{ $('Webhook').item.json.body.data.srcip }}
   Target: {{ $('Webhook').item.json.body.agent.name }}
   Ticket: {{ $('Jira Software Cloud').item.json.key }}
   ```

Publish the workflow. Only a published workflow accepts the production webhook. Check it from the Wazuh VM:

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://192.168.50.10:5678/webhook/wazuh-alert \
  -H "Content-Type: application/json" -d '{}'
```

Expect `200`.

---

## Part H: Jira and Telegram credentials

- **Jira:** create an API token in your Atlassian account (Security, API tokens). Give it an expiry. Store it inside n8n's credential manager, not in a file.
- **Telegram:** message @BotFather, send `/newbot`, and save the token. Send your bot a message, then read your chat ID from `https://api.telegram.org/botYOUR_TOKEN/getUpdates`. Store both in n8n's credential manager.

Revoke any token that appears in a screenshot or chat.

---

## Part I: Test the lab

From Kali, with the DVWA session in your shell only:

```bash
cd ~/mini-soc-lab/scripts
chmod +x *.sh
export DVWA_SESSION='<SESSION>'
./combined_test.sh
./verify_block.sh
unset DVWA_SESSION
```

Wait about 60 seconds, then check the dashboard for rules 100010, 100020 to 100024, and rule 651 (the block). Each detection should produce one Jira ticket and one Telegram message.

---

## Part J: Publish to GitHub

1. On github.com, create an empty repository named `mini-soc-lab`. Do not add a README or licence.
2. Set the commit identity to your no-reply address:
   ```bash
   git config --global user.name "Farhan"
   git config --global user.email "YOUR_ID+USERNAME@users.noreply.github.com"
   ```
3. Run the secret scan. It must print `clean`:
   ```bash
   cd ~/mini-soc-lab
   grep -rnE "ATATT|[0-9]{8,}:[A-Za-z0-9_-]{30,}|PHPSESSID=[a-f0-9]{16,}|@gmail.com" . || echo "clean"
   ```
4. Commit and push:
   ```bash
   git add .
   git status
   git commit -m "Mini SOC lab: Wazuh detection, n8n SOAR, Jira and Telegram"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/mini-soc-lab.git
   git push -u origin main
   ```
5. Open the repository and check that the README, the architecture SVG, the Mermaid diagrams, and the six incident reports render.
