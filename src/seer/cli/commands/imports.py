"""Data import commands."""

from pathlib import Path

import typer
from rich.console import Console

from seer.cli.common import get_db_session
from seer.infrastructure.database.models import SourceAccount
from seer.infrastructure.importers.json_importer import JsonImporter
from seer.infrastructure.importers.csv_importer import CsvImporter
from seer.infrastructure.importers.instagram_export_importer import InstagramExportImporter
from seer.infrastructure.importers.facebook_export_importer import FacebookExportImporter

app = typer.Typer(help="Data import commands")
console = Console()


@app.command("json")
def import_json(
    project_id: int = typer.Option(..., "--project", "-p", help="Project ID"),
    account_id: int = typer.Option(..., "--account", "-a", help="Account ID"),
    file: str = typer.Option(..., "--file", "-f", help="JSON file path"),
) -> None:
    """Import data from a JSON file."""
    session = next(get_db_session())
    
    # Verify account exists
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    if account.project_id != project_id:
        console.print(f"[red]Account {account_id} does not belong to project {project_id}.[/red]")
        raise typer.Exit(1)
    
    file_path = Path(file)
    if not file_path.exists():
        console.print(f"[red]File not found: {file}[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]Importing from JSON: {file}[/bold blue]")
    
    importer = JsonImporter(session, project_id, account_id)
    result = importer.import_from_file(file_path)
    
    console.print(f"[bold green]Import completed![/bold green]")
    console.print(f"Items imported: [cyan]{result['items_imported']}[/cyan]")
    console.print(f"Errors: [cyan]{result['errors']}[/cyan]")
    console.print(f"Collection run ID: [cyan]{result['collection_run_id']}[/cyan]")


@app.command("csv")
def import_csv(
    project_id: int = typer.Option(..., "--project", "-p", help="Project ID"),
    account_id: int = typer.Option(..., "--account", "-a", help="Account ID"),
    file: str = typer.Option(..., "--file", "-f", help="CSV file path"),
) -> None:
    """Import data from a CSV file."""
    session = next(get_db_session())
    
    # Verify account exists
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    if account.project_id != project_id:
        console.print(f"[red]Account {account_id} does not belong to project {project_id}.[/red]")
        raise typer.Exit(1)
    
    file_path = Path(file)
    if not file_path.exists():
        console.print(f"[red]File not found: {file}[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]Importing from CSV: {file}[/bold blue]")
    
    importer = CsvImporter(session, project_id, account_id)
    result = importer.import_from_file(file_path)
    
    console.print(f"[bold green]Import completed![/bold green]")
    console.print(f"Items imported: [cyan]{result['items_imported']}[/cyan]")
    console.print(f"Errors: [cyan]{result['errors']}[/cyan]")
    console.print(f"Collection run ID: [cyan]{result['collection_run_id']}[/cyan]")


@app.command("folder")
def import_folder(
    project_id: int = typer.Option(..., "--project", "-p", help="Project ID"),
    account_id: int = typer.Option(..., "--account", "-a", help="Account ID"),
    path: str = typer.Option(..., "--path", help="Folder path"),
) -> None:
    """Import images from a folder."""
    session = next(get_db_session())
    
    # Verify account exists
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    folder_path = Path(path)
    if not folder_path.exists() or not folder_path.is_dir():
        console.print(f"[red]Folder not found: {path}[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]Importing images from folder: {path}[/bold blue]")
    console.print("[yellow]Folder import not yet implemented in Version 1.[/yellow]")
    console.print("[yellow]This feature will be added in a later version.[/yellow]")


@app.command("instagram")
def import_instagram(
    project_id: int = typer.Option(..., "--project", "-p", help="Project ID"),
    account_id: int = typer.Option(..., "--account", "-a", help="Account ID"),
    path: str = typer.Option(..., "--path", help="Instagram export directory path"),
) -> None:
    """Import data from Instagram export directory."""
    session = next(get_db_session())
    
    # Verify account exists
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    if account.project_id != project_id:
        console.print(f"[red]Account {account_id} does not belong to project {project_id}.[/red]")
        raise typer.Exit(1)
    
    export_path = Path(path)
    if not export_path.exists() or not export_path.is_dir():
        console.print(f"[red]Instagram export directory not found: {path}[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]Importing from Instagram export: {path}[/bold blue]")
    
    importer = InstagramExportImporter(session, project_id, account_id)
    result = importer.import_from_directory(export_path)
    
    console.print(f"[bold green]Import completed![/bold green]")
    console.print(f"Items imported: [cyan]{result['items_imported']}[/cyan]")
    console.print(f"Errors: [cyan]{result['errors']}[/cyan]")
    console.print(f"Collection run ID: [cyan]{result['collection_run_id']}[/cyan]")


@app.command("facebook")
def import_facebook(
    project_id: int = typer.Option(..., "--project", "-p", help="Project ID"),
    account_id: int = typer.Option(..., "--account", "-a", help="Account ID"),
    path: str = typer.Option(..., "--path", help="Facebook export directory path"),
) -> None:
    """Import data from Facebook export directory."""
    session = next(get_db_session())
    
    # Verify account exists
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    if account.project_id != project_id:
        console.print(f"[red]Account {account_id} does not belong to project {project_id}.[/red]")
        raise typer.Exit(1)
    
    export_path = Path(path)
    if not export_path.exists() or not export_path.is_dir():
        console.print(f"[red]Facebook export directory not found: {path}[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]Importing from Facebook export: {path}[/bold blue]")
    
    importer = FacebookExportImporter(session, project_id, account_id)
    result = importer.import_from_directory(export_path)
    
    console.print(f"[bold green]Import completed![/bold green]")
    console.print(f"Items imported: [cyan]{result['items_imported']}[/cyan]")
    console.print(f"Errors: [cyan]{result['errors']}[/cyan]")
    console.print(f"Collection run ID: [cyan]{result['collection_run_id']}[/cyan]")
    
    # Print detailed summary
    console.print("\n[bold]=== Facebook Import Summary ===[/bold]")
    for content_type, stats in result['import_summary'].items():
        if stats['new'] > 0 or stats['errors'] > 0:
            console.print(f"{content_type}:")
            console.print(f"  New: [cyan]{stats['new']}[/cyan]")
            console.print(f"  Errors: [cyan]{stats['errors']}[/cyan]")
