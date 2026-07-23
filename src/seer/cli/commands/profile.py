"""Profile management commands."""

from datetime import datetime
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from sqlalchemy.orm import Session

from seer.cli.common import get_db_session
from seer.infrastructure.database.models import (
    ProfileFact,
    SourceAccount,
    ContentItem,
)

app = typer.Typer(help="Gestión de perfiles - Construir y ver perfiles de análisis social")
console = Console()


@app.command("build")
def build_profile(
    account_id: int = typer.Option(..., "--account", "-a", help="ID de la cuenta"),
) -> None:
    """Construir o actualizar perfil con entrada manual de datos.
    
    En la Versión 1, los datos del perfil se agregan manualmente.
    La extracción automática se agregará en la Versión 3.
    
    Categorías disponibles: identity, academic, work, relationships, interests, routines, digital_presence, trust_entities
    
    Ejemplo:
        seer profile build --account 1
    """
    session: Session = next(get_db_session())
    
    # Verify account exists
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold blue]Building profile for account {account_id} (@{account.username})[/bold blue]")
    console.print("[yellow]In Version 1, profile data must be added manually.[/yellow]")
    console.print("[yellow]Automatic extraction will be added in Version 3.[/yellow]\n")
    
    # Interactive data entry
    console.print("[bold]Add profile facts manually:[/bold]")
    console.print("Enter 'done' when finished\n")
    
    while True:
        category = typer.prompt("Category (identity, academic, work, relationships, interests, routines, digital_presence, trust_entities)", default="identity")
        if category.lower() == "done":
            break
        
        fact_type = typer.prompt("Fact type (e.g., name, university, company, etc.)")
        if fact_type.lower() == "done":
            break
        
        value = typer.prompt("Value")
        if value.lower() == "done":
            break
        
        confidence = typer.prompt("Confidence level (0-100)", default=50)
        
        fact = ProfileFact(
            account_id=account_id,
            category=category,
            fact_type=fact_type,
            value=value,
            confidence_level=int(confidence),
            evidence_count=1,
            is_manual=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        session.add(fact)
        session.commit()
        
        console.print(f"[green]✓ Added: {fact_type} = {value}[/green]\n")
    
    console.print(f"[bold green]Profile building completed![/bold green]")


@app.command("show")
def show_profile(
    account_id: int = typer.Option(..., "--account", "-a", help="ID de la cuenta"),
    plain: bool = typer.Option(False, "--plain", help="Salida en texto plano"),
    json_output: bool = typer.Option(False, "--json", help="Salida en formato JSON"),
) -> None:
    """Mostrar perfil de una cuenta.
    
    Muestra todos los hechos del perfil agrupados por categoría.
    Incluye estadísticas de contenido analizado.
    
    Ejemplo:
        seer profile show --account 1
        seer profile show --account 1 --json
    """
    session: Session = next(get_db_session())
    
    # Verify account exists
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    # Get profile facts
    facts = session.query(ProfileFact).filter(
        ProfileFact.account_id == account_id
    ).order_by(ProfileFact.category, ProfileFact.fact_type).all()
    
    # Get content count
    content_count = session.query(ContentItem).filter(
        ContentItem.account_id == account_id
    ).count()
    
    if json_output:
        import json
        output = {
            "account": {
                "id": account.id,
                "platform": account.platform,
                "username": account.username,
                "display_name": account.display_name,
                "account_type": account.account_type,
            },
            "content_count": content_count,
            "facts": [
                {
                    "id": f.id,
                    "category": f.category,
                    "fact_type": f.fact_type,
                    "value": f.value,
                    "confidence_level": f.confidence_level,
                    "is_manual": f.is_manual,
                }
                for f in facts
            ],
        }
        console.print(json.dumps(output, indent=2))
        return
    
    if plain:
        print(f"SEER - BASIC PROFILE")
        print(f"Account: @{account.username}")
        print(f"Platform: {account.platform}")
        print(f"Type: {account.account_type}")
        print(f"Content items: {content_count}")
        print(f"Profile facts: {len(facts)}")
        print()
        for fact in facts:
            print(f"{fact.category}.{fact_type}: {fact.value} (confidence: {fact.confidence_level}%)")
        return
    
    # Rich output
    console.print(Panel.fit(
        f"[bold blue]SEER — PERFIL BÁSICO[/bold blue]\n\n"
        f"Cuenta: [cyan]@{account.username}[/cyan]\n"
        f"Plataforma: [cyan]{account.platform}[/cyan]\n"
        f"Tipo: [cyan]{'Cuenta de laboratorio' if account.is_laboratory_account else 'Cuenta real'}[/cyan]\n\n"
        f"Publicaciones analizadas: [cyan]{content_count}[/cyan]\n"
        f"Hechos del perfil: [cyan]{len(facts)}[/cyan]",
        title="Perfil"
    ))
    
    if facts:
        console.print("\n[bold blue]Profile Facts:[/bold blue]\n")
        
        # Group by category
        from collections import defaultdict
        facts_by_category = defaultdict(list)
        for fact in facts:
            facts_by_category[fact.category].append(fact)
        
        for category, category_facts in facts_by_category.items():
            console.print(f"[bold green]{category.title()}:[/bold green]")
            for fact in category_facts:
                manual_marker = " [yellow](manual)[/yellow]" if fact.is_manual else ""
                console.print(f"  • [cyan]{fact.fact_type}:[/cyan] {fact.value} [dim](confidence: {fact.confidence_level}%)[/dim]{manual_marker}")
            console.print()
    else:
        console.print("[yellow]No profile facts found. Use 'seer profile build' to add manual data.[/yellow]")
