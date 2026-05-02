"""CLI entry point for ai-sbom."""

from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table
from rich import box

app = typer.Typer(help="ai-sbom: AI supply chain SBOM generator")
console = Console()


@app.command()
def scan(
    project_path: Path = typer.Argument(..., help="Path to the AI project to scan"),
    no_osv: bool = typer.Option(False, "--no-osv", help="Skip OSV vulnerability matching (offline)"),
    output_dir: Path = typer.Option(Path("."), "--output", "-o"),
):
    """Scan an AI project and produce CycloneDX SBOM + JSON report."""
    from src.inventory import scan as do_scan
    from src.output import cyclonedx, report as report_mod

    if not project_path.exists():
        console.print(f"[red]Error:[/] path not found: {project_path}")
        raise typer.Exit(1)

    console.print(f"\n[bold cyan]Scanning[/] [green]{project_path}[/]")
    console.print(f"  OSV matching: {'off' if no_osv else 'on (requires internet)'}")

    inv = do_scan(project_path, match_osv=not no_osv)

    # Summary table
    t = Table(title="Components Discovered", box=box.ROUNDED, show_lines=True)
    t.add_column("Name")
    t.add_column("Kind")
    t.add_column("Trust")
    t.add_column("Version")
    for c in inv.components:
        trust_color = {"vendor": "green", "first-party": "green", "open-source": "cyan",
                       "community": "yellow", "unknown": "red"}.get(c.trust, "white")
        t.add_row(c.name[:40], c.kind, f"[{trust_color}]{c.trust}[/{trust_color}]", c.version or "—")
    console.print(t)

    if inv.vulnerabilities:
        console.print(f"\n[bold red]{len(inv.vulnerabilities)} vulnerability match(es):[/]")
        for v in inv.vulnerabilities:
            console.print(f"  [{v.severity.upper()}] {v.vuln_id} — {v.component_name}: {v.summary[:60]}")

    if inv.scan_errors:
        console.print(f"\n[yellow]Scan warnings:[/]")
        for e in inv.scan_errors:
            console.print(f"  {e}")

    # Write outputs
    output_dir.mkdir(parents=True, exist_ok=True)
    cdx_path = output_dir / "ai-sbom.cdx.json"
    rpt_path = output_dir / "ai-sbom.report.json"
    cyclonedx.write(inv, cdx_path)
    report_mod.write(inv, rpt_path)
    console.print(f"\nOutputs written:")
    console.print(f"  CycloneDX BOM: [bold]{cdx_path}[/]")
    console.print(f"  Report:        [bold]{rpt_path}[/]")
    console.print(f"\nTotal: {len(inv.components)} components, {len(inv.vulnerabilities)} findings")


if __name__ == "__main__":
    app()
