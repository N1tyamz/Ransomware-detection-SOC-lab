#!/usr/bin/env python3
"""Run on the Wazuh server: sudo python3 live_alerts.py  (Ctrl+C to stop)."""
import json, sys, time

path = sys.argv[1] if len(sys.argv) > 1 else "/var/ossec/logs/alerts/alerts.json"
with open(path, encoding="utf-8", errors="replace") as f:
    f.seek(0, 2)
    buf = ""
    print(f"Watching {path} ...")
    try:
        while True:
            buf += f.readline()
            if not buf.endswith("\n"):
                time.sleep(0.5)
                continue
            try:
                a = json.loads(buf)
                r = a["rule"]
                if "ransim" in r.get("groups", []) and r["level"] >= 7:
                    print(f"{a['timestamp']}  L{r['level']:<2} {r['id']}  {r['description']}", flush=True)
            except (ValueError, KeyError):
                pass
            buf = ""
    except KeyboardInterrupt:
        pass
