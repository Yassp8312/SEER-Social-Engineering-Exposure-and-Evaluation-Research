"""Project management commands."""

from datetime import datetime
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session

from seer.cli.common import get_db_session
from seer.infrastructure.database.models import Project

app = typer.Typer(help="Project management commands")
console = Console()


@app.command("create")
def create_project(
    name: str = typer.Option(..., "--name", "-n", help="Project name"),
    responsible: str = typer.Option(..., "--responsible", "-r", help="Responsible person/team"),
    retention_days: int = typer.Option(90, "--retention-days", help="Retention period in days"),
) -> None:
    """Create a new project."""
    session: Session = next(get_db_session())
    
    project = Project(
        name=name,
        responsible=responsible,
        retention_days=retention_days,
        created_at=datetime.utcnow(),
    )
    
    session.add(project)
    session.commit()
    session.refresh(project)
    
    console.print("[bold green]Project created successfully![/bold green]")
    console.print(f"\nID: [cyan]{project.id}[/cyan]")
    console.print(f"Name: [cyan]{project.name}[/cyan]")
    console.print(f"Responsible: [cyan]{project.responsible}[/cyan]")
    console.print(f"Retention: [cyan]{project.retention_days}[/cyan] days")


@app.command("list")
def list_projects(
    archived: bool = typer.Option(False, "--archived", help="Include archived projects"),
) -> None:
    """List all projects."""
    session: Session = next(get_db_session())
    
    query = session.query(Project)
    if not archived:
        query = query.filter(Project.archived == False)
    
    projects = query.order_by(Project.created_at.desc()).all()
    
    if not projects:
        console.print("[yellow]No projects found.[/yellow]")
        return
    
    table = Table(title="Projects")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Responsible", style="blue")
    table.add_column("Retention", style="magenta")
    table.add_column("Created", style="yellow")
    table.add_column("Status", style="red")
    
    for project in projects:
        status = "Archived" if project.archived else "Active"
        table.add_row(
            str(project.id),
            project.name,
            project.responsible,
            f"{project.retention_days} days",
            project.created_at.strftime("%Y-%m-%d"),
            status,
        )
    
    console.print(table)


@app.command("show")
def show_project(
    project_id: int = typer.Option(..., "--id", help="Project ID"),
) -> None:
    """Show project details."""
    session: Session = next(get_db_session())
    
    project = session.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        console.print(f"[red]Project with ID {project_id} not found.[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]Project Details[/bold blue]\n")
    console.print(f"ID: [cyan]{project.id}[/cyan]")
    console.print(f"Name: [cyan]{project.name}[/cyan]")
    console.print(f"Responsible: [cyan]{project.responsible}[/cyan]")
    console.print(f"Retention: [cyan]{project.retention_days}[/cyan] days")
    console.print(f"Created: [cyan]{project.created_at.strftime('%Y-%m-%d %H:%M:%S')}[/cyan]")
    console.print(f"Status: [cyan]{'Archived' if project.archived else 'Active'}[/cyan]")
    console.print(f"\nAccounts: [cyan]{len(project.accounts)}[/cyan]")
    console.print(f"Collection runs: [cyan]{len(project.collection_runs)}[/cyan]")


@app.command("update")
def update_project(
    project_id: int = typer.Option(..., "--id", help="Project ID"),
    name: Optional[str] = typer.Option(None, "--name", help="New project name"),
    responsible: Optional[str] = typer.Option(None, "--responsible", help="New responsible person"),
    retention_days: Optional[int] = typer.Option(None, "--retention-days", help="New retention period"),
) -> None:
    """Update project details."""
    session: Session = next(get_db_session())
    
    project = session.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        console.print(f"[red]Project with ID {project_id} not found.[/red]")
        raise typer.Exit(1)
    
    if name:
        project.name = name
    if responsible:
        project.responsible = responsible
    if retention_days:
        project.retention_days = retention_days
    
    session.commit()
    
    console.print(f"[bold green]Project {project_id} updated successfully![/bold green]")


@app.command("archive")
def archive_project(
    project_id: int = typer.Option(..., "--id", help="Project ID"),
) -> None:
    """Archive a project."""
    session: Session = next(get_db_session())
    
    project = session.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        console.print(f"[red]Project with ID {project_id} not found.[/red]")
        raise typer.Exit(1)
    
    project.archived = True
    session.commit()
    
    console.print(f"[bold green]Project {project_id} archived successfully![/bold green]")


@app.command("delete")
def delete_project(
    project_id: int = typer.Option(..., "--id", help="Project ID"),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation"),
) -> None:
    """Delete a project permanently."""
    session: Session = next(get_db_session())
    
    project = session.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        console.print(f"[red]Project with ID {project_id} not found.[/red]")
        raise typer.Exit(1)
    
    if not yes:
        console.print(f"[yellow]This will permanently delete project '{project.name}' and all its data.[/yellow]")
        confirm = typer.confirm("Are you sure?")
        if not confirm:
            console.print("[yellow]Deletion cancelled.[/yellow]")
            raise typer.Exit()
    
    session.delete(project)
    session.commit()
    
    console.print(f"[bold green]Project {project_id} deleted successfully![/bold green]")
