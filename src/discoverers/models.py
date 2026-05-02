"""Discover model weights via file scan, HuggingFace string literals, and config keys."""

import re
from pathlib import Path
from src.models import Component, Trust

_WEIGHT_EXTENSIONS = {".safetensors", ".gguf", ".bin", ".pt", ".pth", ".onnx"}
_HF_PATTERN = re.compile(r"""["']([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)["']""")
_KNOWN_ORGS = {"openai", "anthropic", "google", "meta-llama", "mistralai", "cohere", "microsoft"}
_WEIGHT_FILE_LIMIT = 200  # don't walk huge trees


def _trust_for_org(org: str) -> Trust:
    return "vendor" if org.lower() in _KNOWN_ORGS else "community"


def run(project_path: Path) -> list[Component]:
    components: list[Component] = []
    seen: set[str] = set()

    # Heuristic 1: weight files on disk
    count = 0
    for path in project_path.rglob("*"):
        if count >= _WEIGHT_FILE_LIMIT:
            break
        if path.suffix in _WEIGHT_EXTENSIONS and path.is_file():
            name = path.stem
            if name not in seen:
                seen.add(name)
                components.append(Component(
                    name=name, kind="model-weight", trust="unknown",
                    properties={"file": str(path.relative_to(project_path))},
                ))
            count += 1

    # Heuristic 2: "org/model" string literals in Python files
    for py_file in project_path.rglob("*.py"):
        try:
            text = py_file.read_text(errors="ignore")
            for match in _HF_PATTERN.finditer(text):
                ref = match.group(1)
                if ref in seen:
                    continue
                parts = ref.split("/")
                if len(parts) == 2:
                    org, model = parts
                    # Skip things that look like file paths or URLs
                    if "." not in org and "." not in model:
                        seen.add(ref)
                        components.append(Component(
                            name=ref,
                            kind="model-weight",
                            trust=_trust_for_org(org),
                            properties={"source_file": str(py_file.relative_to(project_path))},
                        ))
        except Exception:
            pass

    return components
