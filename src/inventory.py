"""Orchestrator: runs all discoverers and matchers, returns InventoryReport."""

from pathlib import Path
from src.models import InventoryReport
from src.discoverers import python_packages, mcp_servers, models, prompts, external_apis
from src.matchers import ai_advisories

DISCOVERERS = [
    ("python_packages", python_packages.run),
    ("mcp_servers", mcp_servers.run),
    ("models", models.run),
    ("prompts", prompts.run),
    ("external_apis", external_apis.run),
]


def scan(project_path: Path, match_osv: bool = True) -> InventoryReport:
    all_components = []
    errors: list[str] = []

    for name, discoverer in DISCOVERERS:
        try:
            found = discoverer(project_path)
            all_components.extend(found)
        except Exception as exc:
            errors.append(f"{name}: {exc}")

    vulns = ai_advisories.run(all_components)

    if match_osv:
        try:
            from src.matchers import osv
            vulns.extend(osv.run(all_components))
        except Exception as exc:
            errors.append(f"osv: {exc}")

    return InventoryReport(
        project_path=str(project_path),
        components=all_components,
        vulnerabilities=vulns,
        scan_errors=errors,
    )
