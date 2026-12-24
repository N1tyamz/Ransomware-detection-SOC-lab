# Incident Report: Simulated Ransomware Activity

> Fill in from your own test run.

| Field | Value |
|---|---|
| Incident ID | IR-001 |
| Analyst | |
| Date / time detected | |
| Affected host | |
| Severity (highest rule level) | |
| Status | |

## 1. Summary

## 2. Timeline
| Time | Event | Rule ID |
|---|---|---|
| | Simulator started | |
| | First locked file | 100100 / 100110 |
| | Burst alert | 100101 / 100111 |
| | Ransom note | 100102 |
| | Restored | |

**Time to detect** (burst alert minus start):

## 3. Evidence
- Process, user and command line (Sysmon Events 1 and 11):
- Number of files affected:
- Screenshots:

## 4. MITRE ATT&CK
- T1486 Data Encrypted for Impact (simulated with encoding)

## 5. Response
- Containment (isolate the host):
- Eradication (stop the process, remove the source):
- Recovery (`ransim.py restore`, verify files):

## 6. Lessons learned and rule tuning
- False positives:
- Gaps (e.g. other extensions or folders would evade these rules):
