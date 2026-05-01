"""Template loading and proposal generation."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from jinja2 import BaseLoader, Environment, TemplateNotFound, StrictUndefined, Undefined


TEMPLATES_DIR = Path(__file__).parent / "templates"
VAULT_TEMPLATES_DIR = Path.home() / "Obsidian/RhendyVault/03_templates/proposals"

# Jinja2 environment: keep unfilled variables as placeholders instead of blowing up
_TOLERANT_ENV = Environment(
    loader=BaseLoader(),
    undefined=Undefined,  # renders empty string for missing vars
    keep_trailing_newline=True,
)

_STRICT_ENV = Environment(
    loader=BaseLoader(),
    undefined=StrictUndefined,  # raises on missing vars
    keep_trailing_newline=True,
)


# ---------------------------------------------------------------------------
# Template introspection
# ---------------------------------------------------------------------------

def list_templates() -> list[dict[str, str]]:
    """Scan templates/ dir and vault templates dir, return list of {name, description}."""
    results: list[dict[str, str]] = []
    seen = set()

    # Built-in templates
    for path in sorted(TEMPLATES_DIR.glob("*.j2")):
        name = path.stem
        seen.add(name)
        desc = _extract_desc(path)
        results.append({"name": name, "description": desc, "source": "builtin"})

    # Vault templates
    if VAULT_TEMPLATES_DIR.is_dir():
        for path in sorted(VAULT_TEMPLATES_DIR.glob("*.j2")):
            name = path.stem
            if name not in seen:
                desc = _extract_desc(path)
                results.append({"name": name, "description": desc, "source": "vault"})

    return results


def _extract_desc(path: Path) -> str:
    desc = ""
    for line in path.read_text().splitlines():
        stripped = line.strip()
        if stripped.startswith("<!-- desc:"):
            desc = stripped.removeprefix("<!-- desc:").removesuffix("-->").strip()
            break
    if not desc:
        desc = path.stem.replace("-", " ").replace(".md", "").title() + " template"
    return desc


# ---------------------------------------------------------------------------
# Template loading
# ---------------------------------------------------------------------------

def load_template(name: str) -> "jinja2.Template":  # noqa: F821
    """Load a Jinja2 template by name (with or without .md.j2 suffix).

    Supports partial resolution:
      - "datathon-proposal" → datathon-proposal.md.j2
      - "datathon-proposal.md" → datathon-proposal.md.j2
      - "datathon-proposal.md.j2" → datathon-proposal.md.j2
    """
    candidates = [name, f"{name}.md.j2", f"{name}.j2"]
    for candidate in candidates:
        path = TEMPLATES_DIR / candidate
        if path.is_file():
            return _TOLERANT_ENV.from_string(path.read_text())
    # Try vault templates
    for candidate in candidates:
        path = VAULT_TEMPLATES_DIR / candidate
        if path.is_file():
            return _TOLERANT_ENV.from_string(path.read_text())
    raise TemplateNotFound(
        f"Template '{name}' not found in {TEMPLATES_DIR}. "
        f"Available: {[t['name'] for t in list_templates()]}"
    )


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------

def generate(
    template_name: str,
    variables: dict[str, Any] | None = None,
    output_path: str | Path | None = None,
) -> str:
    """Render a template with variables and optionally write to file.

    Parameters
    ----------
    template_name: Name of the template (see load_template).
    variables: Dict of Jinja2 variables. Missing keys are left as placeholders.
    output_path: If provided, write rendered content to this file.

    Returns
    -------
    Rendered markdown string.
    """
    template = load_template(template_name)
    variables = variables or {}

    # Inject convenience defaults
    variables.setdefault("date", datetime.now().strftime("%Y-%m-%d"))
    variables.setdefault("year", datetime.now().year)

    rendered = template.render(**variables)

    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(rendered)

    return rendered


def new_proposal(
    title: str,
    template: str,
    data: dict[str, Any] | None = None,
    output_dir: str | Path = ".",
) -> Path:
    """Create a new proposal file from a template.

    Parameters
    ----------
    title: Proposal title (used for filename).
    template: Template name.
    data: Variables dict.
    output_dir: Directory to write the file.

    Returns
    -------
    Path to the generated file.
    """
    data = data or {}
    data.setdefault("title", title)

    # Slugify title for filename
    slug = title.lower().replace(" ", "-")
    # Remove non-alphanumeric chars except hyphens
    slug = "".join(c for c in slug if c.isalnum() or c == "-").strip("-")
    output_path = Path(output_dir) / f"{slug}.md"

    generate(template, data, output_path)
    return output_path
