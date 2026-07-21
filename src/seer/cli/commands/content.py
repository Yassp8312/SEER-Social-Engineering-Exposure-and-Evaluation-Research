"""Content management commands."""

from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session

from seer.cli.common import get_db_session
from seer.infrastructure.database.models import ContentItem, SourceAccount

app = typer.Typer(help="Content management commands")
console = Console()


@app.command("list")
def list_content(
    account_id: int = typer.Option(..., "--account", "-a", help="Account ID"),
    content_type: Optional[str] = typer.Option(None, "--type", "-t", help="Filter by content type (post, comment, contact, login_activity, etc.)"),
    plain: bool = typer.Option(False, "--plain", help="Plain text output"),
    json_output: bool = typer.Option(False, "--json", help="JSON output"),
) -> None:
    """List content items for an account."""
    session: Session = next(get_db_session())
    
    # Verify account exists
    account = session.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    if not account:
        console.print(f"[red]Account with ID {account_id} not found.[/red]")
        raise typer.Exit(1)
    
    # Build query with optional content type filter
    query = session.query(ContentItem).filter(ContentItem.account_id == account_id)
    if content_type:
        query = query.filter(ContentItem.content_type == content_type)
    
    content_items = query.order_by(ContentItem.published_at.desc()).all()
    
    if not content_items:
        console.print("[yellow]No content items found.[/yellow]")
        return
    
    if json_output:
        import json
        output = []
        for item in content_items:
            output.append({
                "id": item.id,
                "content_type": item.content_type,
                "text": item.text,
                "published_at": item.published_at.isoformat() if item.published_at else None,
                "url": item.url,
            })
        console.print(json.dumps(output, indent=2, ensure_ascii=False))
        return
    
    if plain:
        for item in content_items:
            date_str = item.published_at.strftime("%Y-%m-%d") if item.published_at else "N/A"
            text_preview = (item.text[:50] + "...") if item.text and len(item.text) > 50 else (item.text or "N/A")
            print(f"{item.id}\t{date_str}\t{text_preview}")
        return
    
    # Rich table output
    table = Table(title=f"Content for Account {account_id} (@{account.username})")
    table.add_column("ID", style="cyan")
    table.add_column("Date", style="green")
    table.add_column("Content", style="white")
    
    for item in content_items:
        date_str = item.published_at.strftime("%Y-%m-%d") if item.published_at else "N/A"
        text_preview = (item.text[:50] + "...") if item.text and len(item.text) > 50 else (item.text or "N/A")
        table.add_row(str(item.id), date_str, text_preview)
    
    console.print(table)


@app.command("show")
def show_content(
    content_id: int = typer.Option(..., "--id", help="Content ID"),
    plain: bool = typer.Option(False, "--plain", help="Plain text output"),
    json_output: bool = typer.Option(False, "--json", help="JSON output"),
) -> None:
    """Show content item details."""
    session: Session = next(get_db_session())
    
    content = session.query(ContentItem).filter(ContentItem.id == content_id).first()
    
    if not content:
        console.print(f"[red]Content with ID {content_id} not found.[/red]")
        raise typer.Exit(1)
    
    if json_output:
        import json
        output = {
            "id": content.id,
            "account_id": content.account_id,
            "content_type": content.content_type,
            "platform_id": content.platform_id,
            "text": content.text,
            "published_at": content.published_at.isoformat() if content.published_at else None,
            "collected_at": content.collected_at.isoformat(),
            "visibility": content.visibility,
            "url": content.url,
        }
        console.print(json.dumps(output, indent=2))
        return
    
    if plain:
        print(f"ID: {content.id}")
        print(f"Account ID: {content.account_id}")
        print(f"Type: {content.content_type}")
        print(f"Platform ID: {content.platform_id}")
        print(f"Text: {content.text}")
        print(f"Published: {content.published_at}")
        print(f"URL: {content.url}")
        return
    
    console.print(f"[bold blue]Content Details[/bold blue]\n")
    console.print(f"ID: [cyan]{content.id}[/cyan]")
    console.print(f"Account ID: [cyan]{content.account_id}[/cyan]")
    console.print(f"Type: [cyan]{content.content_type}[/cyan]")
    console.print(f"Platform ID: [cyan]{content.platform_id or 'N/A'}[/cyan]")
    console.print(f"Published: [cyan]{content.published_at.strftime('%Y-%m-%d %H:%M:%S') if content.published_at else 'N/A'}[/cyan]")
    console.print(f"Visibility: [cyan]{content.visibility}[/cyan]")
    console.print(f"URL: [cyan]{content.url or 'N/A'}[/cyan]")
    console.print(f"\nText:\n[cyan]{content.text or 'N/A'}[/cyan]")
