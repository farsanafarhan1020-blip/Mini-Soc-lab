# Incident Report 02: SQL Injection

**Rule ID:** 100020 (SOC-A2) | **Level:** 10 | **MITRE:** T1190, Exploit Public-Facing Application (Initial Access)
**Attacker:** 192.168.50.40 | **Target:** Ubuntu-server (192.168.50.20), DVWA at Low security, `/DVWA/vulnerabilities/sqli/`
**Date:** 17 Dec 2026 (all times UTC)

## 1. Attack
A classic `OR 1=1` payload sent to the User ID parameter from the attacker address:

```
curl --interface 192.168.50.40 -G "http://192.168.50.20/DVWA/vulnerabilities/sqli/" \
  --data-urlencode "id=1' OR '1'='1" --data-urlencode "Submit=Submit" -b "PHPSESSID=...; security=low"
```

The session cookie is omitted here. The server returned HTTP 200 with the injected result set.

## 2. Detection
- Request logged by Apache: 09:53:39
- Alert fired: 09:53:40.769, rule 100020, level 10
- **Time to detect: about 1.8 seconds** (range 1 to 2 s, Apache timestamps have one-second resolution)
- Evidence: rule 100020 alert JSON; Apache log line showing the encoded payload `%27+OR+%271%27%3D%271`

## 3. Triage
- Source 192.168.50.40, request to a SQL injection page, payload matches the rule pattern.
- Severity: level 10 (high), confirmed.
- False positive: no. The URL contains an injection payload and the response was a successful 200.

## 4. Response
- Jira ticket: SOC-16 in SOC Alert Manager
- Telegram notification: received
- Automatic block: firewall-drop executed at 09:53:40 (rule 651 logged 09:53:42.775)
- **Time to respond: about 2.0 seconds** (alert to block logged)
- Block duration: 300 seconds, then automatic release

## 5. Verification
- Attacker (192.168.50.40) refused after the block, as shown by the iptables DROP rule on the Dell.
- Analyst (192.168.50.10) remains allowed through the allowlist, so browser testing from the analyst address is not blocked.

## 6. Lessons and improvements
- The rule matches on the URL in the access log, so it catches payloads in the query string. A POST body injection would not be seen by this method.
- The block takes effect after the request has already been served. For a real attack, a web application firewall in front of the application would stop the request before it reaches the database.
