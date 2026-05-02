"""Unit tests for all five discoverers using the sample fixture project."""

import pytest
from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "sample_project"


def test_python_packages_finds_anthropic():
    from src.discoverers.python_packages import run
    comps = run(FIXTURE)
    names = [c.name for c in comps]
    assert "anthropic" in names

def test_python_packages_classifies_langgraph_as_framework():
    from src.discoverers.python_packages import run
    comps = run(FIXTURE)
    lg = next(c for c in comps if c.name == "langgraph")
    assert lg.kind == "agent-framework"

def test_python_packages_classifies_chromadb_as_vector_db():
    from src.discoverers.python_packages import run
    comps = run(FIXTURE)
    chroma = next(c for c in comps if c.name == "chromadb")
    assert chroma.kind == "vector-db"

def test_mcp_servers_finds_official_server():
    from src.discoverers.mcp_servers import run
    comps = run(FIXTURE)
    assert any(c.kind == "mcp-server" and c.trust == "vendor" for c in comps)

def test_mcp_servers_flags_community():
    from src.discoverers.mcp_servers import run
    comps = run(FIXTURE)
    assert any(c.kind == "mcp-server" and c.trust == "community" for c in comps)

def test_models_finds_hf_reference():
    from src.discoverers.models import run
    comps = run(FIXTURE)
    assert any("unverified-author" in c.name for c in comps)

def test_models_community_trust_for_unknown_org():
    from src.discoverers.models import run
    comps = run(FIXTURE)
    comp = next((c for c in comps if "unverified-author" in c.name), None)
    assert comp is not None
    assert comp.trust == "community"

def test_prompts_finds_markdown_template():
    from src.discoverers.prompts import run
    comps = run(FIXTURE)
    assert any(c.kind == "prompt-template" and ".md" in c.name for c in comps)

def test_prompts_finds_inline_system_prompt():
    from src.discoverers.prompts import run
    comps = run(FIXTURE)
    assert any(c.kind == "prompt-template" and "SYSTEM_PROMPT" in c.name for c in comps)

def test_prompts_has_integrity_hash():
    from src.discoverers.prompts import run
    comps = run(FIXTURE)
    for c in comps:
        if c.kind == "prompt-template":
            assert c.provenance.integrity_hash.startswith("sha256:")
            break

def test_external_apis_finds_anthropic():
    from src.discoverers.external_apis import run
    comps = run(FIXTURE)
    assert any(c.name == "anthropic" and c.kind == "external-api" for c in comps)

def test_ai_advisories_flags_community_mcp():
    from src.discoverers.mcp_servers import run as mcp_run
    from src.matchers.ai_advisories import run as adv_run
    comps = mcp_run(FIXTURE)
    matches = adv_run(comps)
    assert any(m.vuln_id == "AI-2024-0002" for m in matches)
