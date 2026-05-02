"""Discover Python packages from pyproject.toml and requirements.txt."""

import re
from pathlib import Path
from src.models import Component, ComponentKind, Trust

_AI_FRAMEWORKS = {"langgraph", "langchain", "langchain-core", "crewai", "autogen", "mcp", "openai-agents"}
_VECTOR_DBS = {"chromadb", "qdrant-client", "pinecone-client", "weaviate-client", "pymilvus"}
_AI_SDKS = {"anthropic", "openai", "google-generativeai", "cohere", "mistralai", "together"}

_VER_RE = re.compile(r"[><=!^~]+(.+)")


def _classify(name: str) -> tuple[ComponentKind, Trust]:
    n = name.lower()
    if n in _AI_FRAMEWORKS:
        return "agent-framework", "open-source"
    if n in _VECTOR_DBS:
        return "vector-db", "open-source"
    if n in _AI_SDKS:
        return "python-package", "vendor"
    return "python-package", "open-source"


def _parse_version(spec: str) -> str:
    m = _VER_RE.search(spec)
    return m.group(1).strip() if m else ""


def run(project_path: Path) -> list[Component]:
    components: list[Component] = []

    # pyproject.toml
    pyproject = project_path / "pyproject.toml"
    if pyproject.exists():
        try:
            import tomllib  # Python 3.11+
        except ImportError:
            import tomli as tomllib
        with open(pyproject, "rb") as f:
            data = tomllib.load(f)
        deps = data.get("project", {}).get("dependencies", [])
        for dep in deps:
            name = re.split(r"[><=!^~\[ ]", dep)[0].strip()
            version = _parse_version(dep)
            kind, trust = _classify(name)
            components.append(Component(name=name, version=version, kind=kind, trust=trust))

    # requirements.txt
    req_file = project_path / "requirements.txt"
    if req_file.exists():
        for line in req_file.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            name = re.split(r"[><=!^~\[ ]", line)[0].strip()
            version = _parse_version(line)
            if not any(c.name == name for c in components):
                kind, trust = _classify(name)
                components.append(Component(name=name, version=version, kind=kind, trust=trust))

    return components
