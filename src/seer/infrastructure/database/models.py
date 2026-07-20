"""SQLAlchemy database models for SEER."""

from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all models."""
    pass


class AccountType(PyEnum):
    """Types of accounts."""
    LABORATORY = "laboratory"
    REAL_AUTHORIZED = "real_authorized"
    REAL_UNAUTHORIZED = "real_unauthorized"


class Platform(PyEnum):
    """Social media platforms."""
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    OTHER = "other"


class ContentType(PyEnum):
    """Types of content."""
    POST = "post"
    COMMENT = "comment"
    BIOGRAPHY = "biography"
    STORY = "story"
    MESSAGE = "message"
    OTHER = "other"


class AuthorizationStatus(PyEnum):
    """Authorization status."""
    AUTHORIZED = "authorized"
    UNAUTHORIZED = "unauthorized"
    PENDING = "pending"


class Project(Base):
    """Project model."""
    __tablename__ = "projects"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    responsible: Mapped[str] = mapped_column(String(255), nullable=False)
    retention_days: Mapped[int] = mapped_column(Integer, default=90)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    archived: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Relationships
    accounts: Mapped[list["SourceAccount"]] = relationship(
        "SourceAccount", back_populates="project", cascade="all, delete-orphan"
    )
    collection_runs: Mapped[list["CollectionRun"]] = relationship(
        "CollectionRun", back_populates="project", cascade="all, delete-orphan"
    )


class SourceAccount(Base):
    """Source account model."""
    __tablename__ = "source_accounts"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False)
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    username: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=True)
    profile_url: Mapped[str] = mapped_column(Text, nullable=True)
    account_type: Mapped[str] = mapped_column(String(50), nullable=False)
    authorization_status: Mapped[str] = mapped_column(
        String(50), default=AuthorizationStatus.PENDING.value
    )
    is_laboratory_account: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="accounts")
    content_items: Mapped[list["ContentItem"]] = relationship(
        "ContentItem", back_populates="account", cascade="all, delete-orphan"
    )
    media_assets: Mapped[list["MediaAsset"]] = relationship(
        "MediaAsset", back_populates="account", cascade="all, delete-orphan"
    )
    profile_facts: Mapped[list["ProfileFact"]] = relationship(
        "ProfileFact", back_populates="account", cascade="all, delete-orphan"
    )
    
    __table_args__ = (
        UniqueConstraint("project_id", "platform", "username", name="uq_project_platform_username"),
    )


class CollectionRun(Base):
    """Collection run model."""
    __tablename__ = "collection_runs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False)
    account_id: Mapped[int] = mapped_column(ForeignKey("source_accounts.id"), nullable=True)
    method: Mapped[str] = mapped_column(String(50), nullable=False)  # scraping, import_json, import_csv, etc.
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="running")  # running, completed, failed, interrupted
    items_collected: Mapped[int] = mapped_column(Integer, default=0)
    errors: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)
    
    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="collection_runs")


class ContentItem(Base):
    """Content item model (posts, comments, etc.)."""
    __tablename__ = "content_items"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("source_accounts.id"), nullable=False)
    collection_run_id: Mapped[int] = mapped_column(ForeignKey("collection_runs.id"), nullable=True)
    content_type: Mapped[str] = mapped_column(String(50), nullable=False)
    platform_id: Mapped[str] = mapped_column(String(255), nullable=True)  # Original ID from platform
    text: Mapped[str] = mapped_column(Text, nullable=True)
    published_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    collected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    visibility: Mapped[str] = mapped_column(String(50), default="public")
    visibility_level: Mapped[str] = mapped_column(String(50), default="PUBLIC")  # PUBLIC, FOLLOWERS_ONLY, PRIVATE_EXPORT, SECURITY_PRIVATE
    url: Mapped[str] = mapped_column(Text, nullable=True)
    
    # Enhanced fields for better analysis
    hashtags: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array of hashtags
    external_urls: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array of external URLs
    owner_name: Mapped[str] = mapped_column(String(255), nullable=True)
    owner_username: Mapped[str] = mapped_column(String(255), nullable=True)
    location: Mapped[str] = mapped_column(String(255), nullable=True)
    mentioned_users: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array of mentioned usernames
    tagged_users: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array of tagged usernames
    media_file_path: Mapped[str] = mapped_column(String(500), nullable=True)
    is_own_post: Mapped[bool] = mapped_column(Boolean, default=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False)
    source_file: Mapped[str] = mapped_column(String(255), nullable=True)  # Original HTML file name
    
    # For comments
    target_post_url: Mapped[str] = mapped_column(Text, nullable=True)
    target_owner: Mapped[str] = mapped_column(String(255), nullable=True)
    
    # Relationships
    account: Mapped["SourceAccount"] = relationship("SourceAccount", back_populates="content_items")
    evidence_items: Mapped[list["EvidenceItem"]] = relationship(
        "EvidenceItem", back_populates="content_item", cascade="all, delete-orphan"
    )
    
    __table_args__ = (
        UniqueConstraint("account_id", "platform_id", name="uq_account_platform_id"),
    )


class MediaAsset(Base):
    """Media asset model (images, videos, etc.)."""
    __tablename__ = "media_assets"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("source_accounts.id"), nullable=False)
    content_item_id: Mapped[int] = mapped_column(ForeignKey("content_items.id"), nullable=True)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_hash: Mapped[str] = mapped_column(String(64), nullable=False)  # SHA-256
    file_size: Mapped[int] = mapped_column(Integer, nullable=True)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=True)
    width: Mapped[int] = mapped_column(Integer, nullable=True)
    height: Mapped[int] = mapped_column(Integer, nullable=True)
    alt_text: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    account: Mapped["SourceAccount"] = relationship("SourceAccount", back_populates="media_assets")


class EvidenceItem(Base):
    """Evidence item model."""
    __tablename__ = "evidence_items"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    content_item_id: Mapped[int] = mapped_column(ForeignKey("content_items.id"), nullable=False)
    evidence_id: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)  # EV-00018
    source_type: Mapped[str] = mapped_column(String(50), nullable=False)  # post, comment, image, manual
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    collected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    method: Mapped[str] = mapped_column(String(50), nullable=False)  # scraping, import, manual
    
    # Relationships
    content_item: Mapped["ContentItem"] = relationship("ContentItem", back_populates="evidence_items")


class ProfileFact(Base):
    """Profile fact model."""
    __tablename__ = "profile_facts"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("source_accounts.id"), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # identity, academic, work, etc.
    fact_type: Mapped[str] = mapped_column(String(50), nullable=False)  # name, university, etc.
    value: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_level: Mapped[float] = mapped_column(Integer, default=50)  # 0-100
    evidence_count: Mapped[int] = mapped_column(Integer, default=1)
    is_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    is_manual: Mapped[bool] = mapped_column(Boolean, default=False)  # Manually added by user
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    account: Mapped["SourceAccount"] = relationship("SourceAccount", back_populates="profile_facts")
