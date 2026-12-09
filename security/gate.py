#!/usr/bin/env python3
"""Security gate : lit les rapports des scanners, applique security/policy.yml,
publie un résumé + des métriques Prometheus, puis décide (exit 0 = autorisé, 1 = bloqué)."""
import argparse, json, os, sys, time, urllib.request
import yaml

SEV_SARIF = {"error": "HIGH", "warning": "MEDIUM", "note": "LOW", "none": "LOW"}
LEVELS = ("CRITICAL", "HIGH", "MEDIUM", "LOW")

def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def gitleaks(path):
    data = load(path)
    return None if data is None else {"HIGH": len(data)}

def sarif(path, use_rule_tags=False):
    data = load(path)
    if data is None:
        return None
    counts = {}
    for run in data.get("runs", []):
        rule_sev, rule_lvl = {}, {}
        for rule in run.get("tool", {}).get("driver", {}).get("rules", []) or []:
            tags = rule.get("properties", {}).get("tags", [])
            rule_sev[rule.get("id")] = next((t for t in tags if t in LEVELS), None)
            rule_lvl[rule.get("id")] = rule.get("defaultConfiguration", {}).get("level")
        for res in run.get("results", []):
            sev = rule_sev.get(res.get("ruleId")) if use_rule_tags else None
            # niveau : celui du résultat, sinon celui de la règle (Semgrep), sinon "warning"
            level = res.get("level") or rule_lvl.get(res.get("ruleId")) or "warning"
            sev = sev or SEV_SARIF.get(level, "MEDIUM")
            counts[sev] = counts.get(sev, 0) + 1
    return counts

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reports", default="reports")
    ap.add_argument("--policy", default="security/policy.yml")
    ap.add_argument("--push", default=os.environ.get("PUSHGATEWAY_URL", ""))
    a = ap.parse_args()

    policy = yaml.safe_load(open(a.policy))["scanners"]
    found = {
        "gitleaks": gitleaks(f"{a.reports}/gitleaks-report.json"),
        "semgrep":  sarif(f"{a.reports}/semgrep.sarif"),
        "trivy":    sarif(f"{a.reports}/trivy.sarif", use_rule_tags=True),
    }

    violations, rows = [], []
    for scanner, counts in found.items():
        rule = policy[scanner]
        if counts is None:
            violations.append(f"{scanner} : rapport manquant (scan non exécuté ?)")
            continue
        rows.append((scanner, counts))
        for sev in rule["block_on"]:
            n = counts.get(sev, 0)
            if n > rule.get("max", 0):
                violations.append(f"{scanner} : {n} résultat(s) {sev} (maximum autorisé : {rule.get('max', 0)})")
    passed = not violations

    md = ["## Security gate : " + ("✅ AUTORISÉ" if passed else "❌ BLOQUÉ"), "",
          "| Scanner | CRITICAL | HIGH | MEDIUM | LOW |", "|---|---|---|---|---|"]
    md += [f"| {s} | " + " | ".join(str(c.get(l, 0)) for l in LEVELS) + " |" for s, c in rows]
    if violations:
        md += ["", "**Violations de la politique :**"] + [f"- {v}" for v in violations]
    report = "\n".join(md)
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(report + "\n")

    if a.push:
        m = ["# TYPE devsecops_findings gauge"]
        m += [f'devsecops_findings{{scanner="{s}",severity="{l}"}} {c.get(l, 0)}' for s, c in rows for l in LEVELS]
        m += ["# TYPE devsecops_gate_passed gauge", f"devsecops_gate_passed {int(passed)}",
              "# TYPE devsecops_gate_last_run_timestamp_seconds gauge",
              f"devsecops_gate_last_run_timestamp_seconds {int(time.time())}", ""]
        req = urllib.request.Request(f"{a.push}/metrics/job/security_gate",
                                     data="\n".join(m).encode(), method="PUT")
        urllib.request.urlopen(req, timeout=5)
        print(f"\nMétriques publiées sur {a.push}")

    sys.exit(0 if passed else 1)

if __name__ == "__main__":
    main()
