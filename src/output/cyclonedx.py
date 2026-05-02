"""Convert InventoryReport to CycloneDX 1.6 JSON using cyclonedx-python-lib."""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from src.models import InventoryReport, ComponentKind

_KIND_TO_TYPE = {
    "model-weight": "machine-learning-model",
    "embedding-model": "machine-learning-model",
    "prompt-template": "data",
    "fine-tune-dataset": "data",
    "python-package": "library",
    "agent-framework": "library",
    "vector-db": "library",
    "mcp-server": "library",
    "external-api": "service",
}


def write(report: InventoryReport, output_path: Path) -> None:
    components = []
    for c in report.components:
        comp: dict = {
            "type": _KIND_TO_TYPE.get(c.kind, "library"),
            "bom-ref": str(uuid.uuid4()),
            "name": c.name,
            "version": c.version or "unknown",
            "properties": [
                {"name": "ai-sbom:kind", "value": c.kind},
                {"name": "ai-sbom:trust", "value": c.trust},
            ],
        }
        if c.provenance.integrity_hash:
            comp["properties"].append({"name": "ai-sbom:integrity-hash", "value": c.provenance.integrity_hash})
        if c.provenance.source_url:
            comp["externalReferences"] = [{"type": "website", "url": c.provenance.source_url}]
        components.append(comp)

    vulnerabilities = []
    for v in report.vulnerabilities:
        vulnerabilities.append({
            "id": v.vuln_id,
            "source": {"name": v.source},
            "ratings": [{"severity": v.severity}],
            "description": v.summary,
        })

    bom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": f"urn:uuid:{uuid.uuid4()}",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tools": [{"name": "ai-sbom", "version": "0.1.0"}],
            "properties": [{"name": "ai-sbom:project", "value": report.project_path}],
        },
        "components": components,
        "vulnerabilities": vulnerabilities,
    }
    output_path.write_text(json.dumps(bom, indent=2))
