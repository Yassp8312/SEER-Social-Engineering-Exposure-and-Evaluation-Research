"""Project management commands."""

from datetime import datetime
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session

from seer.cli.common import get_db_session
from seer.infrastructure.database.models import Project

app = typer.Typer(help="Gestión de proyectos - Crear, listar, actualizar, archivar y eliminar proyectos de investigación")
console = Console()


@app.command("create")
def create_project(
    name: str = typer.Option(..., "--name", "-n", help="Nombre del proyecto (ej: 'Laboratorio Ingeniería Social 2026')"),
    responsible: str = typer.Option(..., "--responsible", "-r", help="Persona o equipo responsable (ej: 'Equipo de investigación')"),
    retention_days: int = typer.Option(90, "--retention-days", help="Período de retención en días (default: 90)"),
) -> None:
    """Crear un nuevo proyecto de investigación.
    
    Ejemplo:
        seer project create --name "Laboratorio 2026" --responsible "Equipo de investigación" --retention-days 90
    """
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
    archived: bool = typer.Option(False, "--archived", help="Incluir proyectos archivados"),
) -> None:
    """Listar todos los proyectos.
    
    Muestra una tabla con todos los proyectos activos (o archivados si se especifica --archived).
    
    Ejemplo:
        seer project list
        seer project list --archived
    """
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
    project_id: int = typer.Option(..., "--id", help="ID del proyecto"),
) -> None:
    """Mostrar detalles de un proyecto específico.
    
    Muestra información completa del proyecto incluyendo cuentas, collection runs y estado.
    
    Ejemplo:
        seer project show --id 1
    """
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
    project_id: int = typer.Option(..., "--id", help="ID del proyecto a actualizar"),
    name: Optional[str] = typer.Option(None, "--name", help="Nuevo nombre del proyecto"),
    responsible: Optional[str] = typer.Option(None, "--responsible", help="Nueva persona responsable"),
    retention_days: Optional[int] = typer.Option(None, "--retention-days", help="Nuevo período de retención en días"),
) -> None:
    """Actualizar detalles de un proyecto.
    
    Permite modificar el nombre, responsable o período de retención de un proyecto existente.
    
    Ejemplo:
        seer project update --id 1 --name "Laboratorio 2026 Actualizado"
    """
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
    project_id: int = typer.Option(..., "--id", help="ID del proyecto a archivar"),
) -> None:
    """Archivar un proyecto.
    
    Marca el proyecto como archivado. Los proyectos archivados no aparecen en la lista por defecto.
    
    Ejemplo:
        seer project archive --id 1
    """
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
    project_id: int = typer.Option(..., "--id", help="ID del proyecto a eliminar"),
    yes: bool = typer.Option(False, "--yes", "-y", help="Saltar confirmación"),
) -> None:
    """Eliminar un proyecto permanentemente.
    
    ⚠️  ADVERTENCIA: Esta acción es irreversible y eliminará todos los datos del proyecto.
    
    Ejemplo:
        seer project delete --id 1
        seer project delete --id 1 --yes  # Sin confirmación
    """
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
