"""Detect external API usage via code patterns and env var names."""

import re
from pathlib import Path
from src.models import Component, Provenance

_API_SIGNATURES: list[tuple[str, str, str]] = [
    ("anthropic", r"anthropic|ANTHROPIC_API_KEY|claude", "https://api.anthropic.com"),
    ("openai", r"openai|OPENAI_API_KEY|gpt-", "https://api.openai.com"),
    ("google-genai", r"google\.generativeai|GOOGLE_API_KEY|gemini", "https://generativelanguage.googleapis.com"),
    ("cohere", r"cohere|COHERE_API_KEY", "https://api.cohere.ai"),
    ("voyageai", r"voyageai|VOYAGE_API_KEY", "https://api.voyageai.com"),
    ("mistral", r"mistralai|MISTRAL_API_KEY", "https://api.mistral.ai"),
    ("together", r"together|TOGETHER_API_KEY", "https://api.together.xyz"),
]


def run(project_path: Path) -> list[Component]:
    components: list[Component] = []
    detected: set[str] = set()

    for py_file in project_path.rglob("*.py"):
        try:
            text = py_file.read_text(errors="ignore")
            for api_name, pattern, endpoint in _API_SIGNATURES:
                if api_name in detected:
                    continue
                if re.search(pattern, text, re.IGNORECASE):
                    detected.add(api_name)
                    components.append(Component(
                        name=api_name,
                        kind="external-api",
                        trust="vendor",
                        provenance=Provenance(source_url=endpoint),
                        properties={"detected_in": str(py_file.relative_to(project_path))},
                    ))
        except Exception:
            pass

    return components
