"""Account management commands."""

from datetime import datetime
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session

from seer.cli.common import get_db_session
from seer.infrastructure.database.models import (
    SourceAccount,
    AccountType,
    Platform,
    AuthorizationStatus,
)

app = typer.Typer(help="Gestión de cuentas - Registrar, listar, actualizar y ver cuentas de redes sociales")
console = Console()


@app.command("add")
def add_account(
    project_id: int = typer.Option(..., "--project", "-p", help="ID del proyecto donde se agregará la cuenta"),
    platform: str = typer.Option(..., "--platform", help="Plataforma (facebook, instagram, twitter, linkedin, other)"),
    username: str = typer.Option(..., "--username", "-u", help="Nombre de usuario en la plataforma"),
    display_name: Optional[str] = typer.Option(None, "--display-name", help="Nombre para mostrar (opcional)"),
    profile_url: Optional[str] = typer.Option(None, "--url", help="URL del perfil (opcional)"),
    account_type: str = typer.Option("laboratory", "--type", "-t", help="Tipo de cuenta (laboratory, real_authorized, real_unauthorized)"),
    authorized: bool = typer.Option(False, "--authorized", help="Marcar como autorizada"),
) -> None:
    """Agregar una nueva cuenta de red social a un proyecto.
    
    Registra una cuenta para monitoreo e importación de datos.
    
    Ejemplo:
        seer account add --project 1 --platform instagram --username seer_lab_alex --type laboratory --authorized
    """
    session: Session = next(get_db_session())
    
    # Validate platform
    try:
        platform_enum = Platform(platform.lower())
    except ValueError:
        console.print(f"[red]Invalid platform: {platform}[/red]")
        console.print("Valid platforms: facebook, instagram, twitter, linkedin, other")
        raise typer.Exit(1)
    
    # Validate account type
    try:
        account_type_enum = AccountType(account_type.lower())
    except ValueError:
        console.print(f"[red]Invalid account type: {account_type}[/red]")
        console.print("Valid types: laboratory, real_authorized, real_unauthorized")
        raise typer.Exit(1)
    
    # Check if project exists
    from seer.infrastructure.database.models import Project
    project = session.query(Project).filter(Project.id == project_id).first()
    if not project:
        console.print(f"[red]Project with ID {project_id} not found.[/red]")
        raise typer.Exit(1)
    
    # Check for duplicate
    existing = session.query(SourceAccount).filter(
        SourceAccount.project_id == project_id,
        SourceAccount.platform == platform_enum.value,
        SourceAccount.username == username,
    ).first()
    
    if existing:
        console.print(f"[yellow]Account already exists for this project.[/yellow]")
        console.print(f"Existing account ID: {existing.id}")
        raise typer.Exit(1)
    
    account = SourceAccount(
        project_id=project_id,
        platform=platform_enum.value,
        username=username,
        display_name=display_name,
        profile_url=profile_url,
        account_type=account_type_enum.value,
        authorization_status=AuthorizationStatus.AUTHORIZED.value if authorized else AuthorizationStatus.PENDING.value,
        is_laboratory_account=(account_type_enum == AccountType.LABORATORY),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    
    session.add(account)
    session.commit()
    session.refresh(account)
    
    console.print("[bold green]Account added successfully![/bold green]")
    console.print(f"\nID: [cyan]{account.id}[/cyan]")
    console.print(f"Platform: [cyan]{account.platform}[/cyan]")
    console.print(f"Username: [cyan]{account.username}[/cyan]")
    console.print(f"Type: [cyan]{account.account_type}[/cyan]")
    console.print(f"Authorization: [cyan]{account.authorization_status}[/cyan]")


@app.command("list")
def list_accounts(
    project_id: Optional[int] = typer.Option(None, "--project", "-p", help="Filtrar por ID de proyecto"),
) -> None:
    """Listar todas las cuentas registradas.
    
    Muestra una tabla con todas las cuentas (o filtradas por proyecto).
    
    Ejemplo:
        seer account list
        seer account list --project 1
    """
    session: Session = next(get_db_session())
    
    query = session.query(SourceAccount)
    if project_id:
        query = query.filter(SourceAccount.project_id == project_id)
    
    accounts = query.order_by(SourceAccount.created_at.desc()).all()
    
    if not accounts:
        console.print("[yellow]No accounts found.[/yellow]")
        return
    
    table = Table(title="Accounts")
    table.add_column("ID", style="cyan")
    table.add_column("Project", style="green")
    table.add_column("Platform", style="blue")
    table.add_column("Username", style="magenta")
    table.add_column("Type", style="yellow")
    table.add_column("Auth", style="red")
    table.add_column("Created", style="white")
    
    for account in accounts:
        table.add_row(
            str(account.id),
            str(account.project_id),
            account.platform,
            account.username,
            account.account_type,
            account.authorization_status,
            account.created_at.strftime("%Y-%m-%d"),
        )
    
    console.print(table)


@app.command("show")
def show_account(
    account_id: int = typer.Option(..., "--id", help="ID de la cuenta"),
) -> None:
    """Mostrar detalles de una cuenta específica.
    
    Muestra información completa incluyendo contenido, media y hechos del perfil.
    
    Ejemplo:
        seer account show --id 1
    """
    session: Session = next(get_db_session())
    
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]Account Details[/bold blue]\n")
    console.print(f"ID: [cyan]{account.id}[/cyan]")
    console.print(f"Project ID: [cyan]{account.project_id}[/cyan]")
    console.print(f"Platform: [cyan]{account.platform}[/cyan]")
    console.print(f"Username: [cyan]{account.username}[/cyan]")
    console.print(f"Display Name: [cyan]{account.display_name or 'N/A'}[/cyan]")
    console.print(f"Profile URL: [cyan]{account.profile_url or 'N/A'}[/cyan]")
    console.print(f"Type: [cyan]{account.account_type}[/cyan]")
    console.print(f"Authorization: [cyan]{account.authorization_status}[/cyan]")
    console.print(f"Laboratory Account: [cyan]{account.is_laboratory_account}[/cyan]")
    console.print(f"Created: [cyan]{account.created_at.strftime('%Y-%m-%d %H:%M:%S')}[/cyan]")
    console.print(f"\nContent items: [cyan]{len(account.content_items)}[/cyan]")
    console.print(f"Media assets: [cyan]{len(account.media_assets)}[/cyan]")
    console.print(f"Profile facts: [cyan]{len(account.profile_facts)}[/cyan]")


@app.command("update")
def update_account(
    account_id: int = typer.Option(..., "--id", help="ID de la cuenta a actualizar"),
    display_name: Optional[str] = typer.Option(None, "--display-name", help="Nuevo nombre para mostrar"),
    profile_url: Optional[str] = typer.Option(None, "--url", help="Nueva URL del perfil"),
    authorized: Optional[bool] = typer.Option(None, "--authorized", help="Estado de autorización (true/false)"),
) -> None:
    """Actualizar detalles de una cuenta.
    
    Permite modificar el nombre, URL o estado de autorización.
    
    Ejemplo:
        seer account update --id 1 --display-name "SEER Lab Alex" --authorized
    """
    session: Session = next(get_db_session())
    
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    if display_name:
        account.display_name = display_name
    if profile_url:
        account.profile_url = profile_url
    if authorized is not None:
        account.authorization_status = AuthorizationStatus.AUTHORIZED.value if authorized else AuthorizationStatus.PENDING.value
    
    account.updated_at = datetime.utcnow()
    session.commit()
    
    console.print(f"[bold green]Account {account_id} updated successfully![/bold green]")
