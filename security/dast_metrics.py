#!/usr/bin/env python3
"""Publie les résultats du scan DAST (rapport JSON de ZAP) dans la Pushgateway."""
import json, os, sys, time, urllib.request

report, outcome = sys.argv[1], sys.argv[2]           # chemin du rapport, statut de l'étape ZAP
risk_names = {"3": "HIGH", "2": "MEDIUM", "1": "LOW", "0": "INFO"}
counts = {name: 0 for name in risk_names.values()}

try:
    data = json.load(open(report))
except FileNotFoundError:
    data = {"site": []}
for site in data.get("site", []):
    for alert in site.get("alerts", []):
        counts[risk_names.get(str(alert.get("riskcode")), "INFO")] += 1

passed = 1 if outcome == "success" else 0
lines = ["# TYPE devsecops_dast_alerts gauge"]
lines += [f'devsecops_dast_alerts{{risk="{k}"}} {v}' for k, v in counts.items()]
lines += ["# TYPE devsecops_dast_passed gauge", f"devsecops_dast_passed {passed}",
          "# TYPE devsecops_dast_last_run_timestamp_seconds gauge",
          f"devsecops_dast_last_run_timestamp_seconds {int(time.time())}", ""]
print("\n".join(lines))

url = os.environ.get("PUSHGATEWAY_URL")
if url:
    req = urllib.request.Request(f"{url}/metrics/job/dast", data="\n".join(lines).encode(), method="PUT")
    urllib.request.urlopen(req, timeout=5)
    print(f"Métriques DAST publiées sur {url}")
