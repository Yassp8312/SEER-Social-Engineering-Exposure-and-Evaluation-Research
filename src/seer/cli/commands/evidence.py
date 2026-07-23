"""Evidence management commands."""

from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session

from seer.cli.common import get_db_session
from seer.infrastructure.database.models import EvidenceItem, ContentItem, SourceAccount

app = typer.Typer(help="Gestión de evidencia - Listar y ver items de evidencia y su relación con contenido")
console = Console()


@app.command("list")
def list_evidence(
    account_id: Optional[int] = typer.Option(None, "--account", "-a", help="Filtrar por ID de cuenta"),
    content_id: Optional[int] = typer.Option(None, "--content", "-c", help="Filtrar por ID de item de contenido"),
    plain: bool = typer.Option(False, "--plain", help="Salida en texto plano"),
    json_output: bool = typer.Option(False, "--json", help="Salida en formato JSON"),
) -> None:
    """Listar items de evidencia.
    
    Muestra todos los items de evidencia (o filtrados por cuenta o contenido).
    Cada evidencia tiene un ID único (EV-XXXXX) y está relacionada con un item de contenido.
    
    Ejemplo:
        seer evidence list --account 1
        seer evidence list --content 1
        seer evidence list --json
    """
    session: Session = next(get_db_session())
    
    # Build query with optional filters
    query = session.query(EvidenceItem).join(ContentItem)
    
    if account_id:
        # Verify account exists
        account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
        if not account:
            console.print(f"[red]Account with ID {account_id} not found.[/red]")
            raise typer.Exit(1)
        query = query.filter(ContentItem.account_id == account_id)
    
    if content_id:
        # Verify content exists
        content = session.query(ContentItem).filter(ContentItem.id == content_id).first()
        if not content:
            console.print(f"[red]Content with ID {content_id} not found.[/red]")
            raise typer.Exit(1)
        query = query.filter(EvidenceItem.content_item_id == content_id)
    
    evidence_items = query.order_by(EvidenceItem.collected_at.desc()).all()
    
    if not evidence_items:
        console.print("[yellow]No evidence items found.[/yellow]")
        return
    
    if json_output:
        import json
        output = []
        for item in evidence_items:
            output.append({
                "id": item.id,
                "evidence_id": item.evidence_id,
                "content_item_id": item.content_item_id,
                "source_type": item.source_type,
                "platform": item.platform,
                "collected_at": item.collected_at.isoformat(),
                "method": item.method,
            })
        console.print(json.dumps(output, indent=2, ensure_ascii=False))
        return
    
    if plain:
        for item in evidence_items:
            date_str = item.collected_at.strftime("%Y-%m-%d %H:%M:%S")
            print(f"{item.id}\t{item.evidence_id}\t{item.source_type}\t{item.platform}\t{date_str}")
        return
    
    # Rich table output
    table = Table(title="Evidence Items")
    table.add_column("ID", style="cyan")
    table.add_column("Evidence ID", style="green")
    table.add_column("Source Type", style="yellow")
    table.add_column("Platform", style="magenta")
    table.add_column("Collected At", style="blue")
    
    for item in evidence_items:
        date_str = item.collected_at.strftime("%Y-%m-%d %H:%M:%S")
        table.add_row(str(item.id), item.evidence_id, item.source_type, item.platform, date_str)
    
    console.print(table)


@app.command("show")
def show_evidence(
    evidence_id: int = typer.Option(..., "--id", help="ID de la evidencia"),
    plain: bool = typer.Option(False, "--plain", help="Salida en texto plano"),
    json_output: bool = typer.Option(False, "--json", help="Salida en formato JSON"),
) -> None:
    """Mostrar detalles de un item de evidencia específico.
    
    Muestra información completa de la evidencia incluyendo su relación con el contenido.
    
    Ejemplo:
        seer evidence show --id 1
        seer evidence show --id 1 --json
    """
    session: Session = next(get_db_session())
    
    evidence = session.query(EvidenceItem).filter(EvidenceItem.id == evidence_id).first()
    
    if not evidence:
        console.print(f"[red]Evidence with ID {evidence_id} not found.[/red]")
        raise typer.Exit(1)
    
    # Get related content item
    content = session.query(ContentItem).filter(ContentItem.id == evidence.content_item_id).first()
    
    if json_output:
        import json
        output = {
            "id": evidence.id,
            "evidence_id": evidence.evidence_id,
            "content_item_id": evidence.content_item_id,
            "source_type": evidence.source_type,
            "platform": evidence.platform,
            "collected_at": evidence.collected_at.isoformat(),
            "method": evidence.method,
            "content_item": {
                "id": content.id if content else None,
                "content_type": content.content_type if content else None,
                "text": content.text if content else None,
            } if content else None,
        }
        console.print(json.dumps(output, indent=2))
        return
    
    if plain:
        print(f"ID: {evidence.id}")
        print(f"Evidence ID: {evidence.evidence_id}")
        print(f"Content Item ID: {evidence.content_item_id}")
        print(f"Source Type: {evidence.source_type}")
        print(f"Platform: {evidence.platform}")
        print(f"Collected At: {evidence.collected_at}")
        print(f"Method: {evidence.method}")
        if content:
            print(f"Content Type: {content.content_type}")
            print(f"Content Text: {content.text[:100]}..." if content.text and len(content.text) > 100 else f"Content Text: {content.text}")
        return
    
    console.print(f"[bold blue]Evidence Details[/bold blue]\n")
    console.print(f"ID: [cyan]{evidence.id}[/cyan]")
    console.print(f"Evidence ID: [cyan]{evidence.evidence_id}[/cyan]")
    console.print(f"Content Item ID: [cyan]{evidence.content_item_id}[/cyan]")
    console.print(f"Source Type: [cyan]{evidence.source_type}[/cyan]")
    console.print(f"Platform: [cyan]{evidence.platform}[/cyan]")
    console.print(f"Collected At: [cyan]{evidence.collected_at.strftime('%Y-%m-%d %H:%M:%S')}[/cyan]")
    console.print(f"Method: [cyan]{evidence.method}[/cyan]")
    
    if content:
        console.print(f"\n[bold]Related Content:[/bold]")
        console.print(f"Content Type: [cyan]{content.content_type}[/cyan]")
        console.print(f"Platform ID: [cyan]{content.platform_id or 'N/A'}[/cyan]")
        console.print(f"Published: [cyan]{content.published_at.strftime('%Y-%m-%d %H:%M:%S') if content.published_at else 'N/A'}[/cyan]")
        console.print(f"\nText Preview:")
        text_preview = (content.text[:200] + "...") if content.text and len(content.text) > 200 else (content.text or "N/A")
        console.print(f"[cyan]{text_preview}[/cyan]")
