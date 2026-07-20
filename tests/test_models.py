"""Tests for database models."""

from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from seer.infrastructure.database.models import (
    Base,
    Project,
    SourceAccount,
    CollectionRun,
    ContentItem,
    MediaAsset,
    EvidenceItem,
    ProfileFact,
    AccountType,
    Platform,
    AuthorizationStatus,
    ContentType,
)


@pytest.fixture
def in_memory_db():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture
def db_session(in_memory_db):
    """Create a database session for testing."""
    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(bind=in_memory_db)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_project_creation(db_session: Session):
    """Test creating a project."""
    project = Project(
        name="Test Project",
        responsible="Test User",
        retention_days=90,
        archived=False,
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    
    assert project.id is not None
    assert project.name == "Test Project"
    assert project.responsible == "Test User"
    assert project.retention_days == 90
    assert project.archived is False
    assert project.created_at is not None


def test_account_creation(db_session: Session):
    """Test creating a source account."""
    project = Project(name="Test Project", responsible="Test User")
    db_session.add(project)
    db_session.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
        authorization_status=AuthorizationStatus.AUTHORIZED.value,
        is_laboratory_account=True,
    )
    db_session.add(account)
    db_session.commit()
    db_session.refresh(account)
    
    assert account.id is not None
    assert account.project_id == project.id
    assert account.platform == Platform.INSTAGRAM.value
    assert account.username == "test_user"
    assert account.is_laboratory_account is True


def test_account_unique_constraint(db_session: Session):
    """Test that account unique constraint works."""
    project = Project(name="Test Project", responsible="Test User")
    db_session.add(project)
    db_session.commit()
    
    account1 = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
    )
    db_session.add(account1)
    db_session.commit()
    
    # Try to create duplicate account
    account2 = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
    )
    db_session.add(account2)
    
    with pytest.raises(Exception):  # Should raise integrity error
        db_session.commit()


def test_content_item_creation(db_session: Session):
    """Test creating a content item."""
    project = Project(name="Test Project", responsible="Test User")
    db_session.add(project)
    db_session.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
    )
    db_session.add(account)
    db_session.commit()
    
    content = ContentItem(
        account_id=account.id,
        content_type=ContentType.POST.value,
        platform_id="post_123",
        text="Test post content",
        published_at=datetime.utcnow(),
    )
    db_session.add(content)
    db_session.commit()
    db_session.refresh(content)
    
    assert content.id is not None
    assert content.account_id == account.id
    assert content.content_type == ContentType.POST.value
    assert content.text == "Test post content"


def test_evidence_item_creation(db_session: Session):
    """Test creating an evidence item."""
    project = Project(name="Test Project", responsible="Test User")
    db_session.add(project)
    db_session.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
    )
    db_session.add(account)
    db_session.commit()
    
    content = ContentItem(
        account_id=account.id,
        content_type=ContentType.POST.value,
        text="Test content",
    )
    db_session.add(content)
    db_session.commit()
    
    evidence = EvidenceItem(
        content_item_id=content.id,
        evidence_id="EV-00001",
        source_type=ContentType.POST.value,
        platform=Platform.INSTAGRAM.value,
        method="import_json",
    )
    db_session.add(evidence)
    db_session.commit()
    db_session.refresh(evidence)
    
    assert evidence.id is not None
    assert evidence.evidence_id == "EV-00001"
    assert evidence.content_item_id == content.id


def test_profile_fact_creation(db_session: Session):
    """Test creating a profile fact."""
    project = Project(name="Test Project", responsible="Test User")
    db_session.add(project)
    db_session.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
    )
    db_session.add(account)
    db_session.commit()
    
    fact = ProfileFact(
        account_id=account.id,
        category="identity",
        fact_type="name",
        value="Test User",
        confidence_level=80,
        is_manual=True,
    )
    db_session.add(fact)
    db_session.commit()
    db_session.refresh(fact)
    
    assert fact.id is not None
    assert fact.account_id == account.id
    assert fact.category == "identity"
    assert fact.fact_type == "name"
    assert fact.value == "Test User"
    assert fact.confidence_level == 80
    assert fact.is_manual is True


def test_cascade_delete_project(db_session: Session):
    """Test that deleting a project cascades to accounts."""
    project = Project(name="Test Project", responsible="Test User")
    db_session.add(project)
    db_session.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
    )
    db_session.add(account)
    db_session.commit()
    
    account_id = account.id
    
    db_session.delete(project)
    db_session.commit()
    
    # Account should be deleted due to cascade
    deleted_account = db_session.query(SourceAccount).filter(
        SourceAccount.id == account_id
    ).first()
    assert deleted_account is None


def test_collection_run_creation(db_session: Session):
    """Test creating a collection run."""
    project = Project(name="Test Project", responsible="Test User")
    db_session.add(project)
    db_session.commit()
    
    run = CollectionRun(
        project_id=project.id,
        method="import_json",
        status="running",
        items_collected=0,
        errors=0,
    )
    db_session.add(run)
    db_session.commit()
    db_session.refresh(run)
    
    assert run.id is not None
    assert run.project_id == project.id
    assert run.method == "import_json"
    assert run.status == "running"
