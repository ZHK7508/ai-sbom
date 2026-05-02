"""Match Python packages against OSV vulnerability database."""

import httpx
from src.models import Component, VulnerabilityMatch

_OSV_BATCH_URL = "https://api.osv.dev/v1/querybatch"


def run(components: list[Component]) -> list[VulnerabilityMatch]:
    packages = [
        c for c in components
        if c.kind == "python-package" and c.version
    ]
    if not packages:
        return []

    queries = [
        {"package": {"name": c.name, "ecosystem": "PyPI"}, "version": c.version}
        for c in packages
    ]

    try:
        resp = httpx.post(_OSV_BATCH_URL, json={"queries": queries}, timeout=15.0)
        resp.raise_for_status()
        results = resp.json().get("results", [])
    except Exception:
        return []

    matches: list[VulnerabilityMatch] = []
    for pkg, result in zip(packages, results):
        for vuln in result.get("vulns", []):
            severity = "unknown"
            for sev in vuln.get("severity", []):
                if sev.get("type") == "CVSS_V3":
                    score = float(sev.get("score", 0))
                    if score >= 9.0:
                        severity = "critical"
                    elif score >= 7.0:
                        severity = "high"
                    elif score >= 4.0:
                        severity = "medium"
                    else:
                        severity = "low"
                    break

            fixed = ""
            for affected in vuln.get("affected", []):
                for rng in affected.get("ranges", []):
                    for ev in rng.get("events", []):
                        if "fixed" in ev:
                            fixed = ev["fixed"]
                            break

            matches.append(VulnerabilityMatch(
                component_name=pkg.name,
                vuln_id=vuln.get("id", "UNKNOWN"),
                severity=severity,
                summary=vuln.get("summary", "")[:200],
                fixed_version=fixed,
                source="osv",
            ))
    return matches
