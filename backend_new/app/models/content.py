"""Content model for managing KOL-created content."""
from datetime import datetime, timezone
from enum import Enum
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    JSON,
    Index,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class ContentType(str, Enum):
    """Content type enum."""
    IMAGE_TEXT = "image_text"  # 图文
    VIDEO = "video"  # 视频
    LIVESTREAM = "livestream"  # 直播
    SHORT_VIDEO = "short_video"  # 短视频


class ContentStatus(str, Enum):
    """Content status enum."""
    DRAFT = "draft"  # 草稿
    PENDING_REVIEW = "pending_review"  # 待审核
    APPROVED = "approved"  # 已审核
    PUBLISHED = "published"  # 已发布
    TAKEN_DOWN = "taken_down"  # 已下架


class Content(Base):
    """Content model."""

    __tablename__ = "contents"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    project_kol_id = Column(Integer, ForeignKey("project_kol_list.id", ondelete="CASCADE"), nullable=False, index=True)
    kol_id = Column(Integer, ForeignKey("kols.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Content basic info
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    content_type = Column(
        SQLEnum(ContentType, native_enum=False, length=50),
        nullable=False,
        index=True,
    )
    
    # Publishing info
    platform = Column(String(50), nullable=False, index=True)  # xiaohongshu, douyin, etc.
    platform_content_id = Column(String(100), nullable=True)  # Platform's content ID
    content_url = Column(String(500), nullable=True)  # URL to the content
    
    # Status
    status = Column(
        SQLEnum(ContentStatus, native_enum=False, length=50),
        nullable=False,
        default=ContentStatus.DRAFT,
        index=True,
    )
    
    # Dates
    scheduled_publish_date = Column(DateTime(timezone=True), nullable=True)
    actual_publish_date = Column(DateTime(timezone=True), nullable=True)
    review_date = Column(DateTime(timezone=True), nullable=True)
    
    # Performance metrics (updated periodically)
    metrics = Column(JSON, nullable=True, default=dict)  # {views, likes, comments, shares, etc.}
    last_metrics_update = Column(DateTime(timezone=True), nullable=True)
    
    # Additional data
    tags = Column(JSON, nullable=True, default=list)  # Content tags
    notes = Column(Text, nullable=True)  # Internal notes
    
    # Metadata
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewed_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    project = relationship("Project", back_populates="contents")
    project_kol = relationship("ProjectKOLList", back_populates="contents")
    kol = relationship("KOL", back_populates="contents")
    creator = relationship("User", foreign_keys=[created_by])
    reviewer = relationship("User", foreign_keys=[reviewed_by])

    # Indexes for common queries
    __table_args__ = (
        Index("ix_contents_project_status", "project_id", "status"),
        Index("ix_contents_kol_platform", "kol_id", "platform"),
        Index("ix_contents_publish_date", "actual_publish_date"),
    )

    def __repr__(self) -> str:
        return f"<Content(id={self.id}, title={self.title}, type={self.content_type}, status={self.status})>"

    @property
    def is_published(self) -> bool:
        """Check if content is published."""
        return self.status == ContentStatus.PUBLISHED

    @property
    def total_engagement(self) -> int:
        """Calculate total engagement (likes + comments + shares)."""
        if not self.metrics:
            return 0
        return (
            self.metrics.get("likes", 0)
            + self.metrics.get("comments", 0)
            + self.metrics.get("shares", 0)
        )

    @property
    def engagement_rate(self) -> float:
        """Calculate engagement rate (engagement / views)."""
        if not self.metrics or not self.metrics.get("views"):
            return 0.0
        views = self.metrics.get("views", 0)
        if views == 0:
            return 0.0
        return (self.total_engagement / views) * 100
