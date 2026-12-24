<p align="center"><img src="docs/banner.svg" alt="Ransomware Detection Lab (illustrative banner)" width="100%"></p>

<p align="center">
<img src="https://img.shields.io/badge/Wazuh-4.14-3b82f6?style=for-the-badge">
<img src="https://img.shields.io/badge/Sysmon-Windows-0ea5e9?style=for-the-badge">
<img src="https://img.shields.io/badge/Python-3-facc15?style=for-the-badge">
<img src="https://img.shields.io/badge/MITRE_ATT%26CK-T1486-ef4444?style=for-the-badge">
</p>

<p align="center"><a href="#requirements">Requirements</a> · <a href="#3-run-the-attack">Run</a> · <a href="#detection-rules">Rules</a> · <a href="reports/incident-report.md">Report</a></p>

> **Status:** simulator tested; Wazuh detection rules not yet verified on a live lab.

# Ransomware Detection & SOC Lab

Simulates ransomware-like mass file changes on a Windows VM and raises real-time alerts in Wazuh, using Sysmon and File Integrity Monitoring (FIM).

## Architecture
```mermaid
flowchart LR
  subgraph W[Windows VM]
    A[ransim.py] --> F[Dummy files]
    F --> S[Sysmon]
    F --> I[File Integrity Monitoring]
  end
  S --> G[Wazuh agent]
  I --> G
  G --> M[Wazuh 4.14 server] --> D[Dashboard alerts]
```

> Educational use only. Run inside a VM you own. The simulator only touches dummy files in `C:\ransim_sandbox` and is reversible.

## What to build
- [ ] Virtual lab with Wazuh and one Windows machine
- [ ] Script that renames dummy files in bulk
- [ ] Alert rule for sudden file changes
- [ ] Short incident report

## Requirements
| VM | OS | Suggested size |
|---|---|---|
| Wazuh server | Ubuntu Server 24.04 (x86_64 or ARM64) | 4 vCPU, 8 GB RAM, 50 GB |
| Endpoint | Windows 10/11 (Windows 11 ARM on Apple Silicon) | 2 vCPU, 4 GB RAM, 40 GB |

Both VMs must reach each other (UTM: *Shared Network*). This lab targets Wazuh **4.14**. Wazuh 5.0 changed the detection engine, so these XML rules are not written for it.

## 1. Wazuh server (Ubuntu)
```bash
curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh
sudo bash ./wazuh-install.sh -a        # save the admin password it prints
sudo cp wazuh/ransim_rules.xml /var/ossec/etc/rules/
sudo chown wazuh:wazuh /var/ossec/etc/rules/ransim_rules.xml
sudo systemctl restart wazuh-manager
```
Dashboard: `https://<SERVER_IP>`

## 2. Windows endpoint (PowerShell as Administrator, in the repo folder)
Install Python 3 and [Sysmon](https://learn.microsoft.com/sysinternals/downloads/sysmon), then:
```powershell
# Sysmon: use Sysmon64a.exe on ARM64, Sysmon64.exe on x64
.\Sysmon64.exe -accepteula -i sysmon\sysmonconfig.xml

# Create the dummy files BEFORE starting the agent
python simulator\ransim.py setup

# Wazuh agent
Invoke-WebRequest https://packages.wazuh.com/4.x/windows/wazuh-agent-4.14.7-1.msi -OutFile wazuh-agent.msi
msiexec.exe /i wazuh-agent.msi /q WAZUH_MANAGER="<SERVER_IP>"
```
Append `wazuh/agent_ossec_snippet.xml` to `C:\Program Files (x86)\ossec-agent\ossec.conf`, then:
```powershell
Restart-Service WazuhSvc   # or: NET START WazuhSvc on first install
```
Wait about a minute for the first FIM scan.

## 3. Run the attack
On the server (optional terminal view):
```bash
sudo python3 tools/live_alerts.py
```
On Windows:
```powershell
python simulator\ransim.py attack
python simulator\ransim.py restore
```
In the dashboard, open **Threat Hunting** and filter `rule.groups: ransim`.

## Detection rules
| Rule | Level | Detects |
|---|---|---|
| 100100 / 100101 | 7 / 12 | Locked file / mass creation (FIM) |
| 100102 | 12 | Ransom note |
| 100103 / 100104 | 3 / 10 | File change or deletion / burst |
| 100110 / 100111 | 6 / 13 | Locked file / burst (Sysmon, with process) |

## Troubleshooting
- No agent in dashboard: check `ossec-agent\ossec.log` and ports 1514/1515.
- No FIM alerts: the sandbox must exist when the agent starts; restart the agent.
- No Sysmon alerts: check Event Viewer > Applications and Services Logs > Microsoft > Windows > Sysmon.
- Test with a slower run: `ransim.py attack --delay 0.5`.

## Tests
```bash
python -m unittest discover tests
```

## Report
Complete [reports/incident-report.md](reports/incident-report.md) and add screenshots to `docs/`.
