"""JSON data importer for SEER."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from sqlalchemy.orm import Session

from seer.infrastructure.database.models import (
    ContentItem,
    EvidenceItem,
    CollectionRun,
    ContentType,
)


class JsonImporter:
    """Import data from JSON files."""
    
    def __init__(self, session: Session, project_id: int, account_id: int):
        self.session = session
        self.project_id = project_id
        self.account_id = account_id
    
    def import_from_file(self, file_path: Path) -> Dict[str, Any]:
        """Import data from a JSON file."""
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Create collection run
        collection_run = CollectionRun(
            project_id=self.project_id,
            account_id=self.account_id,
            method="import_json",
            started_at=datetime.utcnow(),
            status="running",
        )
        self.session.add(collection_run)
        self.session.commit()
        self.session.refresh(collection_run)
        
        # Import content items
        items_imported = 0
        errors = 0
        
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict) and "items" in data:
            items = data["items"]
        else:
            items = [data]
        
        for item_data in items:
            try:
                self._import_content_item(item_data, collection_run.id)
                items_imported += 1
            except Exception as e:
                errors += 1
                print(f"Error importing item: {e}")
        
        # Update collection run
        collection_run.finished_at = datetime.utcnow()
        collection_run.status = "completed" if errors == 0 else "completed_with_errors"
        collection_run.items_collected = items_imported
        collection_run.errors = errors
        self.session.commit()
        
        return {
            "items_imported": items_imported,
            "errors": errors,
            "collection_run_id": collection_run.id,
        }
    
    def _import_content_item(self, item_data: Dict[str, Any], collection_run_id: int) -> None:
        """Import a single content item."""
        content_type = item_data.get("content_type", "post")
        text = item_data.get("text")
        published_at_str = item_data.get("published_at")
        platform_id = item_data.get("platform_id")
        url = item_data.get("url")
        
        # Parse date
        published_at = None
        if published_at_str:
            try:
                published_at = datetime.fromisoformat(published_at_str.replace("Z", "+00:00"))
            except ValueError:
                pass
        
        # Create content item
        content_item = ContentItem(
            account_id=self.account_id,
            collection_run_id=collection_run_id,
            content_type=content_type,
            platform_id=platform_id,
            text=text,
            published_at=published_at,
            collected_at=datetime.utcnow(),
            visibility=item_data.get("visibility", "public"),
            url=url,
        )
        self.session.add(content_item)
        self.session.commit()
        self.session.refresh(content_item)
        
        # Create evidence item
        evidence_id = self._generate_evidence_id()
        evidence_item = EvidenceItem(
            content_item_id=content_item.id,
            evidence_id=evidence_id,
            source_type=content_type,
            platform=item_data.get("platform", "unknown"),
            collected_at=datetime.utcnow(),
            method="import_json",
        )
        self.session.add(evidence_item)
        self.session.commit()
    
    def _generate_evidence_id(self) -> str:
        """Generate a unique evidence ID."""
        # Simple implementation - could be improved
        count = self.session.query(EvidenceItem).count()
        return f"EV-{count:05d}"
