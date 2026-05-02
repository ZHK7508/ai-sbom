from typing import Literal, Any
from pydantic import BaseModel

Trust = Literal["first-party", "vendor", "open-source", "community", "unknown"]
ComponentKind = Literal[
    "python-package", "model-weight", "embedding-model", "vector-db",
    "mcp-server", "agent-framework", "prompt-template", "fine-tune-dataset",
    "external-api",
]


class Provenance(BaseModel):
    source_url: str = ""
    source_org: str = ""
    fetched_via: str = ""
    integrity_hash: str = ""
    signature_verified: bool = False


class Component(BaseModel):
    name: str
    version: str = ""
    kind: ComponentKind
    trust: Trust
    provenance: Provenance = Provenance()
    properties: dict[str, Any] = {}


class VulnerabilityMatch(BaseModel):
    component_name: str
    vuln_id: str
    severity: str
    summary: str
    fixed_version: str = ""
    source: str = "osv"


class InventoryReport(BaseModel):
    project_path: str
    components: list[Component]
    vulnerabilities: list[VulnerabilityMatch] = []
    scan_errors: list[str] = []
