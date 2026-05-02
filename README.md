# ai-sbom

AI supply-chain SBOM generator. Scans an AI project and produces a CycloneDX 1.6 bill of materials covering Python packages, MCP servers, model weights, prompt templates, and external API dependencies — then cross-references components against AI-specific advisories and the OSV vulnerability database.

## What it discovers

| Discoverer | Sources | Component kinds |
|---|---|---|
| `python_packages` | `pyproject.toml`, `requirements*.txt` | `python-package`, `agent-framework`, `vector-db` |
| `mcp_servers` | `mcp.json`, `claude_desktop_config.json` | `mcp-server` |
| `models` | Source files (HuggingFace `from_pretrained` refs) | `model-weight`, `embedding-model` |
| `prompts` | `*.md` prompts, inline `SYSTEM_PROMPT` variables | `prompt-template` |
| `external_apis` | Source files (Anthropic, OpenAI, Cohere, etc.) | `external-api` |

## Trust classification

| Trust level | Assigned to |
|---|---|
| `vendor` | Officially published MCP servers (`@modelcontextprotocol/*`) |
| `open-source` | PyPI packages from known orgs |
| `community` | Unknown-org HuggingFace models, community MCP servers |
| `unknown` | Anything the discoverer cannot classify |

## Quickstart

```bash
git clone <repo>
cd ai-sbom
uv sync

# Scan a project (offline — no OSV network call)
uv run ai-sbom scan /path/to/your/ai-project --no-osv

# Full scan with OSV vulnerability matching (requires internet)
uv run ai-sbom scan /path/to/your/ai-project

# Write outputs to a specific directory
uv run ai-sbom scan /path/to/your/ai-project --output ./sbom-out/
```

Output files:

```
sbom-out/
├── ai-sbom.cdx.json      # CycloneDX 1.6 BOM
└── ai-sbom.report.json   # Internal JSON report
```

## Example output

```
┌──────────────────────┬─────────────────┬─────────────┬─────────┐
│ Name                 │ Kind            │ Trust       │ Version │
├──────────────────────┼─────────────────┼─────────────┼─────────┤
│ anthropic            │ python-package  │ open-source │ 0.97.0  │
│ langgraph            │ agent-framework │ open-source │ 1.1.10  │
│ chromadb             │ vector-db       │ open-source │ 1.5.8   │
│ @mcp/server-files    │ mcp-server      │ vendor      │ latest  │
│ my-custom-mcp        │ mcp-server      │ community   │ —       │
│ unverified/model     │ model-weight    │ community   │ —       │
│ prompts/system.md    │ prompt-template │ first-party │ —       │
│ anthropic (API)      │ external-api    │ vendor      │ —       │
└──────────────────────┴─────────────────┴─────────────┴─────────┘

1 vulnerability match:
  [MEDIUM] AI-2024-0002 — my-custom-mcp: unverified community MCP server
```

## Advisory matching

`feeds/ai_advisories.json` contains AI-specific rules not yet in CVE/OSV:

- **AI-2024-0001** — community model weights without integrity verification
- **AI-2024-0002** — unverified community MCP servers

Add entries to this file to extend coverage without code changes.

## Prompt integrity

Prompt templates get a `sha256:` hash in their provenance field:

```json
{
  "name": "prompts/system.md",
  "kind": "prompt-template",
  "provenance": {
    "integrity_hash": "sha256:a3f2..."
  }
}
```

This lets you detect prompt tampering between scans.

## Development

```bash
# Run tests (uses a fixture project in tests/fixtures/sample_project)
uv run pytest tests/ -v
```
