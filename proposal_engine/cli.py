"""CLI interface for Proposal Engine."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from . import __version__
from .generator import generate, list_templates, load_template, new_proposal, TEMPLATES_DIR, VAULT_TEMPLATES_DIR
from .builder import build

console = Console()

_json_output = False
_quiet_mode = False

TYPE_MAP = {
    "datathon": "datathon-proposal",
    "competition": "datathon-proposal",
    "report": "competition-report",
    "paper": "academic-paper",
    "project": "project-proposal",
    "weekly": "weekly-report",
    "elevaite": "elevaite-proposal",
    "dicoding": "dicoding-submission",
}


def _out(msg=""):
    if not _quiet_mode:
        console.print(msg)


def _resolve_template(template: str | None, type_name: str | None) -> str:
    if template:
        return template
    if type_name and type_name in TYPE_MAP:
        return TYPE_MAP[type_name]
    if type_name:
        return type_name
    raise click.ClickException(
        "Specify --template or --type. Run 'proposal-engine templates' to see options."
    )


def _interactive_data(template_name: str) -> dict:
    data: dict = {}
    data["title"] = click.prompt("📝 Title", default="Untitled Proposal")
    data["team"] = click.prompt("👥 Team name", default="")
    members_str = click.prompt("👤 Team members (comma-separated)", default="")
    data["members"] = [m.strip() for m in members_str.split(",") if m.strip()]
    data["institution"] = click.prompt("🏫 Institution", default="")
    data["date"] = click.prompt("📅 Date", default=_today())

    if "datathon" in template_name or "competition" in template_name:
        data["event"] = click.prompt("🏆 Event/Competition name", default="")
        data["problem"] = click.prompt("🔍 Problem statement (brief)", default="")
        data["approach"] = click.prompt("💡 Proposed approach (brief)", default="")

    if "elevaite" in template_name:
        data["event"] = click.prompt("🏆 Event name", default="elevAIte")
        data["problem"] = click.prompt("🔍 Problem statement", default="")
        data["solution"] = click.prompt("💡 Solution overview", default="")
        data["tech_stack"] = click.prompt("🔧 Tech stack", default="")
        data["impact"] = click.prompt("📊 Expected impact", default="")

    if "dicoding" in template_name:
        data["course"] = click.prompt("📚 Course name", default="")
        data["learning_path"] = click.prompt("🎯 Learning path", default="")
        data["project_name"] = click.prompt("💻 Project name", default="")

    if "paper" in template_name:
        data["abstract"] = click.prompt("📄 Abstract (brief)", default="")
        data["keywords"] = click.prompt("🏷️  Keywords (comma-separated)", default="")

    if "project" in template_name:
        data["background"] = click.prompt("📋 Background (brief)", default="")
        data["objectives"] = click.prompt("🎯 Objectives (brief)", default="")

    if "weekly" in template_name:
        data["accomplishments"] = click.prompt("✅ Accomplishments this week", default="")
        data["blockers"] = click.prompt("🚧 Blockers", default="")
        data["next_week"] = click.prompt("➡️  Next week goals", default="")

    return data


def _today() -> str:
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d")


@click.group()
@click.version_option(__version__, prog_name="proposal-engine")
@click.option("--json", "json_flag", is_flag=True, help="Output as JSON")
@click.option("--quiet", "-q", is_flag=True, help="Suppress non-essential output")
def main(json_flag, quiet):
    """Proposal Engine — Template-driven proposal writing engine."""
    global _json_output, _quiet_mode
    _json_output = json_flag
    _quiet_mode = quiet


@main.command()
@click.option("--title", "-t", help="Proposal title")
@click.option("--type", "type_name",
              type=click.Choice(list(TYPE_MAP.keys()) + [
                  "datathon-proposal", "competition-report", "academic-paper",
                  "project-proposal", "weekly-report", "elevaite-proposal", "dicoding-submission"
              ], case_sensitive=False),
              help="Proposal type")
@click.option("--template", "-T", help="Template name (overrides --type)")
@click.option("--data", "-d", help="JSON string with template variables")
@click.option("--output", "-o", help="Output directory", default=".")
def new(title, type_name, template, data, output):
    """Create a new proposal from a template."""
    tmpl_name = _resolve_template(template, type_name)

    if data:
        try:
            variables = json.loads(data)
        except json.JSONDecodeError as e:
            raise click.ClickException(f"Invalid JSON in --data: {e}")
    else:
        console.print("\n[bold cyan]🚀 Proposal Engine — Interactive Mode[/bold cyan]")
        console.print(f"[dim]Template: {tmpl_name}[/dim]\n")
        variables = _interactive_data(tmpl_name)

    if title:
        variables.setdefault("title", title)
    if "title" not in variables:
        variables["title"] = "Untitled Proposal"

    # Default output to vault active dir if "."
    if output == ".":
        vault_active = Path.home() / "Obsidian/RhendyVault/03_active"
        if vault_active.is_dir():
            output = str(vault_active)

    output_path = new_proposal(title=variables["title"], template=tmpl_name, data=variables, output_dir=output)

    if _json_output:
        print(json.dumps({"status": "created", "path": str(output_path), "template": tmpl_name}))
    else:
        _out(f"\n[bold green]✅ Created:[/bold green] {output_path}")


@main.command("templates")
def list_tmpl():
    """List available templates."""
    templates = list_templates()

    if _json_output:
        print(json.dumps(templates))
        return

    table = Table(title="📋 Available Templates", show_header=True, header_style="bold cyan")
    table.add_column("Name", style="green")
    table.add_column("Description")

    for t in templates:
        table.add_row(t["name"], t["description"])

    console.print(table)


@main.command("list-templates")
def list_templates_alias():
    """List available templates (alias for 'templates')."""
    templates = list_templates()

    if _json_output:
        print(json.dumps(templates))
        return

    table = Table(title="📋 Available Templates", show_header=True, header_style="bold cyan")
    table.add_column("Name", style="green")
    table.add_column("Source", style="dim")
    table.add_column("Description")

    for t in templates:
        source = "vault" if t.get("source") == "vault" else "builtin"
        table.add_row(t["name"], source, t["description"])

    console.print(table)


@main.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("--output", "-o", required=True, help="Output file path (.pdf, .docx)")
def build_cmd(input_file, output):
    """Build a markdown file to PDF or DOCX."""
    result = build(input_file, output)
    if _json_output:
        print(json.dumps({"status": "built", "input": input_file, "output": str(result)}))
    else:
        _out(f"[bold green]✅ Built:[/bold green] {result}")


main.add_command(build_cmd, name="build")


@main.command("list")
def list_proposals():
    """List generated proposals in the current directory."""
    md_files = sorted(Path(".").glob("*.md"))
    if not md_files:
        _out("[dim]No markdown files found in current directory.[/dim]")
        return

    if _json_output:
        print(json.dumps([{"file": str(f), "size": f.stat().st_size} for f in md_files]))
        return

    table = Table(title="📄 Proposals in Current Directory", show_header=True, header_style="bold cyan")
    table.add_column("File", style="green")
    table.add_column("Size", justify="right")
    table.add_column("Modified")

    for f in md_files:
        stat = f.stat()
        size = f"{stat.st_size / 1024:.1f} KB"
        from datetime import datetime
        modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
        table.add_row(str(f), size, modified)

    console.print(table)


if __name__ == "__main__":
    main()
