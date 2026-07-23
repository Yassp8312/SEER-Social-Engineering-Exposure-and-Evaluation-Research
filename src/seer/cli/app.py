"""Main CLI application for SEER."""

import sys
from pathlib import Path

import typer
from rich.console import Console

from seer import __version__
from seer.cli.commands import project, account, imports, content, profile, evidence

app = typer.Typer(
    name="seer",
    help="SEER - Sistema de Evaluación de Exposición y Riesgo ante la Ingeniería Social",
    add_completion=False,
)
console = Console()

# Register subcommands
app.add_typer(project.app, name="project", help="Project management commands")
app.add_typer(account.app, name="account", help="Account management commands")
app.add_typer(imports.app, name="import", help="Data import commands")
app.add_typer(content.app, name="content", help="Content management commands")
app.add_typer(profile.app, name="profile", help="Profile management commands")
app.add_typer(evidence.app, name="evidence", help="Evidence management commands")


def version_callback(value: bool) -> None:
    """Show version and exit."""
    if value:
        console.print(f"SEER version [bold green]{__version__}[/bold green]")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        None,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
) -> None:
    """SEER - Sistema de Evaluación de Exposición y Riesgo ante la Ingeniería Social."""
    pass


@app.command()
def init() -> None:
    """Initialize SEER workspace."""
    from seer.configuration import ensure_workspace, get_config, save_config
    from alembic.config import Config
    from alembic import command
    import os
    
    console.print("[bold blue]Initializing SEER workspace...[/bold blue]")
    
    # Create workspace directories
    workspace = ensure_workspace()
    console.print(f"✓ Workspace created: [green]{workspace}[/green]")
    
    # Save default configuration
    config = get_config()
    save_config(config)
    console.print(f"✓ Configuration saved: [green]{config.config_path}[/green]")
    
    # Run Alembic migrations (this will create the database and tables)
    # Find the alembic.ini file relative to the package installation
    import seer
    seer_dir = Path(seer.__file__).parent.parent.parent
    alembic_ini = seer_dir / "alembic.ini"
    
    if not alembic_ini.exists():
        console.print(f"[yellow]Warning: alembic.ini not found at {alembic_ini}[/yellow]")
        console.print("[yellow]Skipping database migrations. Database will be created on first use.[/yellow]")
    else:
        # Change to the project directory to run Alembic
        original_cwd = os.getcwd()
        try:
            os.chdir(seer_dir)
            alembic_cfg = Config(str(alembic_ini))
            command.upgrade(alembic_cfg, "head")
            console.print(f"✓ Database initialized: [green]{config.database_path}[/green]")
            console.print("✓ Database migrations applied")
        finally:
            os.chdir(original_cwd)
    
    console.print("\n[bold green]SEER initialized successfully![/bold green]")
    console.print(f"\nWorkspace: {workspace}")
    console.print(f"Database: {config.database_path}")
    console.print(f"Config: {config.config_path}")
    console.print("\nRun [bold]seer --help[/bold] to see available commands.")


if __name__ == "__main__":
    app()
