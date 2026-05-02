"""Discover prompt templates in well-known directories and inline Python assignments."""

import hashlib
import re
from pathlib import Path
from src.models import Component, Provenance

_PROMPT_DIRS = {"prompts", "templates", "system_prompts", "prompt_templates"}
_PROMPT_EXTS = {".md", ".txt", ".jinja", ".j2", ".jinja2"}
_INLINE_PATTERN = re.compile(
    r"""(SYSTEM_PROMPT|SYSTEM|PROMPT_TEMPLATE|BASE_PROMPT)\s*=\s*(?:f?["']{3})(.*?)(?:["']{3})""",
    re.DOTALL,
)


def _sha256(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()[:16]


def run(project_path: Path) -> list[Component]:
    components: list[Component] = []
    seen: set[str] = set()

    # Scan prompt directories
    for dir_name in _PROMPT_DIRS:
        prompt_dir = project_path / dir_name
        if not prompt_dir.is_dir():
            continue
        for f in prompt_dir.rglob("*"):
            if f.suffix in _PROMPT_EXTS and f.is_file():
                try:
                    text = f.read_text(errors="ignore")
                    h = _sha256(text)
                    if h in seen:
                        continue
                    seen.add(h)
                    components.append(Component(
                        name=str(f.relative_to(project_path)),
                        kind="prompt-template",
                        trust="first-party",
                        provenance=Provenance(integrity_hash=h),
                        properties={"chars": len(text)},
                    ))
                except Exception:
                    pass

    # Scan inline SYSTEM_PROMPT = """...""" assignments
    for py_file in project_path.rglob("*.py"):
        try:
            text = py_file.read_text(errors="ignore")
            for match in _INLINE_PATTERN.finditer(text):
                var_name = match.group(1)
                content = match.group(2)
                h = _sha256(content)
                if h in seen:
                    continue
                seen.add(h)
                components.append(Component(
                    name=f"{py_file.relative_to(project_path)}::{var_name}",
                    kind="prompt-template",
                    trust="first-party",
                    provenance=Provenance(integrity_hash=h),
                    properties={"chars": len(content), "inline": True},
                ))
        except Exception:
            pass

    return components
