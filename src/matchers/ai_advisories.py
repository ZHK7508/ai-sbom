"""Match components against the local AI advisory feed."""

import json
from pathlib import Path
from src.models import Component, VulnerabilityMatch

_FEED = Path(__file__).parent.parent.parent / "feeds" / "ai_advisories.json"


def run(components: list[Component]) -> list[VulnerabilityMatch]:
    try:
        advisories = json.loads(_FEED.read_text())
    except Exception:
        return []

    matches: list[VulnerabilityMatch] = []
    for adv in advisories:
        affected_kinds = set(adv.get("affected_kinds", []))
        affected_trust = set(adv.get("affected_trust", []))
        for c in components:
            if c.kind in affected_kinds and c.trust in affected_trust:
                matches.append(VulnerabilityMatch(
                    component_name=c.name,
                    vuln_id=adv["id"],
                    severity=adv["severity"],
                    summary=adv["summary"],
                    fixed_version="",
                    source="ai-advisory",
                ))
    return matches
