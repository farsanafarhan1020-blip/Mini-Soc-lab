# Setup guide

Use an isolated, authorized lab. The exact interface names, static addressing, rule contents, and integration settings were not supplied; replace the placeholders using the reviewed lab plan. Never commit credentials or session cookies.

## Build steps

1. **Kali network setup:** create the lab connection with NetworkManager, for example `nmcli connection add type wifi ifname wlan0 con-name YOUR_WIFI ssid YOUR_WIFI`. Use `YOUR_WIFI` as the connection/SSID placeholder and enter credentials interactively; do not put a Wi-Fi password in a command or this repository.
2. **Dell static IP and netplan:** configure the Dell's static address in its netplan YAML using the approved lab address, prefix, route, and DNS values. Those values were not provided. Validate with `sudo netplan generate` before applying.
3. **Apache and DVWA:** install Apache and deploy DVWA on the intended Ubuntu Server target, following the upstream installation instructions. Keep it isolated from untrusted networks.
4. **UFW rules:** apply only the reviewed lab policy. The required allowlist and port list were not provided; do not infer them from the verification addresses.
5. **VirtualBox and Wazuh OVA:** install VirtualBox, import the Wazuh 4.14 OVA, and configure its lab network using the approved addressing plan.
6. **Wazuh agent:** install the agent on the intended endpoint, set the manager address from the lab plan, and verify agent connectivity.
7. **Custom rules:** merge reviewed local rules into the Wazuh server configuration. The files in `configs/` are placeholders, not copies of the live server configuration.
8. **Integration and active response:** configure the intended alert integration and active-response action from the original lab values. Keep all tokens and credentials in the service's secret store, never in exported files.
9. **n8n in Docker:** deploy n8n using the official Docker guidance. Secure its instance and credentials; the JSON in `n8n/` is an empty export placeholder.
10. **Jira and Telegram:** configure Jira Cloud and the Telegram bot in n8n using `YOUR_EMAIL`, `YOUR_TOKEN`, and `YOUR_CHAT_ID` placeholders in documentation only. Store actual credentials in n8n's credential store. Jira and Telegram require internet access.

## GitHub publish steps

The repository already exists as a public repository. For a fresh, empty repository, the commands below show the requested publish sequence. Run from the project directory and replace `YOUR_ID+USERNAME` with the account's GitHub no-reply address.

1. Create an empty repository on github.com named `mini-soc-lab`. Do not initialize a README or license.
2. Configure git with the no-reply address:

   ```sh
   git config user.email "YOUR_ID+USERNAME@users.noreply.github.com"
   ```

3. Run the secret scan:

   ```sh
   grep -rnE 'AT''ATT|[0-9]{8,}:[A-Za-z0-9_-]{30,}|PHPSESSID=[a-f0-9]{16,}|[@]gmail[.]com' --exclude-dir=.git . || echo clean
   ```

4. Initialize, stage, review, commit, and push:

   ```sh
   git init
   git add .
   git status
   git commit -m "Mini SOC lab: Wazuh detection, n8n SOAR, Jira and Telegram"
   git branch -M main
   git remote add origin https://github.com/farsanafarhan1020-blip/mini-soc-lab.git
   git push -u origin main
   ```

5. Open the repository on GitHub and check that the README, Mermaid diagram, and PNG render.
