"""Tests for data persistence."""

import json
import tempfile
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from seer.infrastructure.database.models import (
    Base,
    Project,
    SourceAccount,
    ContentItem,
    ProfileFact,
    AccountType,
    Platform,
)


@pytest.fixture
def persistent_db():
    """Create a persistent SQLite database file for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_seer.db"
        # Use WAL mode to reduce locking issues on Windows
        engine = create_engine(f"sqlite:///{db_path}", connect_args={"timeout": 30})
        Base.metadata.create_all(bind=engine)
        yield db_path, engine
        # Cleanup: dispose engine
        engine.dispose()


def test_project_persistence(persistent_db):
    """Test that project data persists across sessions."""
    db_path, engine = persistent_db
    SessionLocal = sessionmaker(bind=engine)
    
    # Session 1: Create project
    session1 = SessionLocal()
    project = Project(
        name="Persistence Test Project",
        responsible="Test User",
        retention_days=180,
    )
    session1.add(project)
    session1.commit()
    project_id = project.id
    session1.close()
    
    # Session 2: Verify project still exists
    session2 = SessionLocal()
    retrieved_project = session2.query(Project).filter(
        Project.id == project_id
    ).first()
    
    assert retrieved_project is not None
    assert retrieved_project.name == "Persistence Test Project"
    assert retrieved_project.responsible == "Test User"
    assert retrieved_project.retention_days == 180
    session2.close()


def test_account_persistence(persistent_db):
    """Test that account data persists across sessions."""
    db_path, engine = persistent_db
    SessionLocal = sessionmaker(bind=engine)
    
    # Session 1: Create project and account
    session1 = SessionLocal()
    project = Project(name="Test Project", responsible="Test User")
    session1.add(project)
    session1.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="persistent_user",
        account_type=AccountType.LABORATORY.value,
    )
    session1.add(account)
    session1.commit()
    account_id = account.id
    session1.close()
    
    # Session 2: Verify account still exists
    session2 = SessionLocal()
    retrieved_account = session2.query(SourceAccount).filter(
        SourceAccount.id == account_id
    ).first()
    
    assert retrieved_account is not None
    assert retrieved_account.username == "persistent_user"
    assert retrieved_account.platform == Platform.INSTAGRAM.value
    session2.close()


def test_content_persistence(persistent_db):
    """Test that content data persists across sessions."""
    db_path, engine = persistent_db
    SessionLocal = sessionmaker(bind=engine)
    
    # Session 1: Create project, account, and content
    session1 = SessionLocal()
    project = Project(name="Test Project", responsible="Test User")
    session1.add(project)
    session1.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
    )
    session1.add(account)
    session1.commit()
    
    content = ContentItem(
        account_id=account.id,
        content_type="post",
        text="This is a persistent test post",
        platform_id="post_persistent_1",
    )
    session1.add(content)
    session1.commit()
    content_id = content.id
    session1.close()
    
    # Session 2: Verify content still exists
    session2 = SessionLocal()
    retrieved_content = session2.query(ContentItem).filter(
        ContentItem.id == content_id
    ).first()
    
    assert retrieved_content is not None
    assert retrieved_content.text == "This is a persistent test post"
    assert retrieved_content.platform_id == "post_persistent_1"
    session2.close()


def test_profile_fact_persistence(persistent_db):
    """Test that profile fact data persists across sessions."""
    db_path, engine = persistent_db
    SessionLocal = sessionmaker(bind=engine)
    
    # Session 1: Create project, account, and profile fact
    session1 = SessionLocal()
    project = Project(name="Test Project", responsible="Test User")
    session1.add(project)
    session1.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="test_user",
        account_type=AccountType.LABORATORY.value,
    )
    session1.add(account)
    session1.commit()
    
    fact = ProfileFact(
        account_id=account.id,
        category="identity",
        fact_type="name",
        value="Persistent Name",
        confidence_level=95,
        is_manual=True,
    )
    session1.add(fact)
    session1.commit()
    fact_id = fact.id
    session1.close()
    
    # Session 2: Verify profile fact still exists
    session2 = SessionLocal()
    retrieved_fact = session2.query(ProfileFact).filter(
        ProfileFact.id == fact_id
    ).first()
    
    assert retrieved_fact is not None
    assert retrieved_fact.category == "identity"
    assert retrieved_fact.fact_type == "name"
    assert retrieved_fact.value == "Persistent Name"
    assert retrieved_fact.confidence_level == 95
    assert retrieved_fact.is_manual is True
    session2.close()


def test_multiple_sessions_data_integrity(persistent_db):
    """Test that data remains consistent across multiple sessions."""
    db_path, engine = persistent_db
    SessionLocal = sessionmaker(bind=engine)
    
    # Session 1: Create initial data
    session1 = SessionLocal()
    project = Project(name="Multi-session Test", responsible="Test User")
    session1.add(project)
    session1.commit()
    project_id = project.id
    session1.close()
    
    # Session 2: Add account
    session2 = SessionLocal()
    account = SourceAccount(
        project_id=project_id,
        platform=Platform.INSTAGRAM.value,
        username="user1",
        account_type=AccountType.LABORATORY.value,
    )
    session2.add(account)
    session2.commit()
    account_id = account.id
    session2.close()
    
    # Session 3: Add content
    session3 = SessionLocal()
    content = ContentItem(
        account_id=account_id,
        content_type="post",
        text="Multi-session content",
    )
    session3.add(content)
    session3.commit()
    content_id = content.id
    session3.close()
    
    # Session 4: Verify all data exists
    session4 = SessionLocal()
    
    project = session4.query(Project).filter(Project.id == project_id).first()
    assert project is not None
    assert project.name == "Multi-session Test"
    
    account = session4.query(SourceAccount).filter(SourceAccount.id == account_id).first()
    assert account is not None
    assert account.username == "user1"
    
    content = session4.query(ContentItem).filter(ContentItem.id == content_id).first()
    assert content is not None
    assert content.text == "Multi-session content"
    
    session4.close()


def test_update_persistence(persistent_db):
    """Test that updates persist across sessions."""
    db_path, engine = persistent_db
    SessionLocal = sessionmaker(bind=engine)
    
    # Session 1: Create and update project
    session1 = SessionLocal()
    project = Project(name="Original Name", responsible="Test User")
    session1.add(project)
    session1.commit()
    project_id = project.id
    
    # Update project
    project.name = "Updated Name"
    project.retention_days = 365
    session1.commit()
    session1.close()
    
    # Session 2: Verify updates persisted
    session2 = SessionLocal()
    retrieved_project = session2.query(Project).filter(
        Project.id == project_id
    ).first()
    
    assert retrieved_project is not None
    assert retrieved_project.name == "Updated Name"
    assert retrieved_project.retention_days == 365
    session2.close()


def test_delete_persistence(persistent_db):
    """Test that deletions persist across sessions."""
    db_path, engine = persistent_db
    SessionLocal = sessionmaker(bind=engine)
    
    # Session 1: Create and delete project
    session1 = SessionLocal()
    project = Project(name="To Delete", responsible="Test User")
    session1.add(project)
    session1.commit()
    project_id = project.id
    
    # Delete project
    session1.delete(project)
    session1.commit()
    session1.close()
    
    # Session 2: Verify deletion persisted
    session2 = SessionLocal()
    deleted_project = session2.query(Project).filter(
        Project.id == project_id
    ).first()
    
    assert deleted_project is None
    session2.close()


def test_database_file_exists(persistent_db):
    """Test that database file is created and persists."""
    db_path, engine = persistent_db
    
    # Verify database file exists
    assert db_path.exists()
    
    # Create a session and add data
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    project = Project(name="File Test", responsible="Test User")
    session.add(project)
    session.commit()
    session.close()
    
    # Verify file still exists after session close
    assert db_path.exists()
    
    # Verify file has content (not empty)
    assert db_path.stat().st_size > 0


def test_large_dataset_persistence(persistent_db):
    """Test persistence with a larger dataset."""
    db_path, engine = persistent_db
    SessionLocal = sessionmaker(bind=engine)
    
    # Session 1: Create large dataset
    session1 = SessionLocal()
    project = Project(name="Large Dataset Test", responsible="Test User")
    session1.add(project)
    session1.commit()
    
    account = SourceAccount(
        project_id=project.id,
        platform=Platform.INSTAGRAM.value,
        username="bulk_user",
        account_type=AccountType.LABORATORY.value,
    )
    session1.add(account)
    session1.commit()
    
    # Add 100 content items
    content_ids = []
    for i in range(100):
        content = ContentItem(
            account_id=account.id,
            content_type="post",
            text=f"Test post {i}",
            platform_id=f"post_{i}",
        )
        session1.add(content)
        session1.commit()
        content_ids.append(content.id)
    
    session1.close()
    
    # Session 2: Verify all items persisted
    session2 = SessionLocal()
    all_content = session2.query(ContentItem).filter(
        ContentItem.account_id == account.id
    ).all()
    
    assert len(all_content) == 100
    assert all_content[0].text == "Test post 0"
    assert all_content[99].text == "Test post 99"
    session2.close()
