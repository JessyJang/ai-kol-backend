"""Pydantic schemas for Content API."""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, field_validator

from app.models.content import ContentType, ContentStatus


class ContentBase(BaseModel):
    """Base schema for Content."""

    title: str = Field(..., min_length=1, max_length=200, description="Content title")
    description: Optional[str] = Field(None, description="Content description")
    content_type: ContentType = Field(..., description="Type of content")
    platform: str = Field(..., min_length=1, max_length=50, description="Publishing platform")
    platform_content_id: Optional[str] = Field(None, max_length=100, description="Platform's content ID")
    content_url: Optional[str] = Field(None, max_length=500, description="URL to the content")
    scheduled_publish_date: Optional[datetime] = Field(None, description="Scheduled publish date")
    tags: Optional[List[str]] = Field(default_factory=list, description="Content tags")
    notes: Optional[str] = Field(None, description="Internal notes")


class ContentCreate(ContentBase):
    """Schema for creating a new content."""

    project_id: int = Field(..., gt=0, description="Project ID")
    project_kol_id: int = Field(..., gt=0, description="ProjectKOL ID")
    kol_id: int = Field(..., gt=0, description="KOL ID")
    status: ContentStatus = Field(default=ContentStatus.DRAFT, description="Initial status")


class ContentUpdate(BaseModel):
    """Schema for updating content."""

    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    platform_content_id: Optional[str] = Field(None, max_length=100)
    content_url: Optional[str] = Field(None, max_length=500)
    scheduled_publish_date: Optional[datetime] = None
    actual_publish_date: Optional[datetime] = None
    tags: Optional[List[str]] = None
    notes: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = Field(None, description="Performance metrics")

    @field_validator("metrics")
    @classmethod
    def validate_metrics(cls, v: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Validate metrics structure."""
        if v is not None:
            allowed_keys = {"views", "likes", "comments", "shares", "saves", "clicks", "conversions"}
            for key in v.keys():
                if key not in allowed_keys:
                    raise ValueError(f"Invalid metric key: {key}. Allowed: {allowed_keys}")
                if not isinstance(v[key], (int, float)):
                    raise ValueError(f"Metric value for {key} must be a number")
        return v


class ContentStatusUpdate(BaseModel):
    """Schema for updating content status."""

    status: ContentStatus = Field(..., description="New status")
    notes: Optional[str] = Field(None, description="Notes about status change")
    actual_publish_date: Optional[datetime] = Field(None, description="Actual publish date for published status")


class ContentMetricsUpdate(BaseModel):
    """Schema for updating content metrics."""

    metrics: Dict[str, Any] = Field(..., description="Performance metrics")

    @field_validator("metrics")
    @classmethod
    def validate_metrics(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        """Validate metrics structure."""
        allowed_keys = {"views", "likes", "comments", "shares", "saves", "clicks", "conversions"}
        for key in v.keys():
            if key not in allowed_keys:
                raise ValueError(f"Invalid metric key: {key}. Allowed: {allowed_keys}")
            if not isinstance(v[key], (int, float)):
                raise ValueError(f"Metric value for {key} must be a number")
        return v


class ContentInDB(ContentBase):
    """Schema for Content from database."""

    id: int
    project_id: int
    project_kol_id: int
    kol_id: int
    status: ContentStatus
    actual_publish_date: Optional[datetime]
    review_date: Optional[datetime]
    metrics: Optional[Dict[str, Any]]
    last_metrics_update: Optional[datetime]
    created_by: Optional[int]
    reviewed_by: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ContentResponse(ContentInDB):
    """Schema for Content API response."""

    is_published: bool = Field(..., description="Whether content is published")
    total_engagement: int = Field(..., description="Total engagement count")
    engagement_rate: float = Field(..., description="Engagement rate percentage")

    @classmethod
    def from_db_model(cls, content: Any) -> "ContentResponse":
        """Create response from database model."""
        return cls(
            **content.__dict__,
            is_published=content.is_published,
            total_engagement=content.total_engagement,
            engagement_rate=content.engagement_rate,
        )


class ContentListResponse(BaseModel):
    """Schema for paginated content list response."""

    items: List[ContentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ContentFilter(BaseModel):
    """Schema for filtering content."""

    project_id: Optional[int] = Field(None, description="Filter by project ID")
    project_kol_id: Optional[int] = Field(None, description="Filter by project_kol ID")
    kol_id: Optional[int] = Field(None, description="Filter by KOL ID")
    content_type: Optional[ContentType] = Field(None, description="Filter by content type")
    platform: Optional[str] = Field(None, description="Filter by platform")
    status: Optional[ContentStatus] = Field(None, description="Filter by status")
    published_after: Optional[datetime] = Field(None, description="Filter by published after date")
    published_before: Optional[datetime] = Field(None, description="Filter by published before date")
    has_metrics: Optional[bool] = Field(None, description="Filter by whether has metrics")


class ContentStatistics(BaseModel):
    """Schema for content statistics."""

    total_contents: int = Field(..., description="Total number of contents")
    by_status: Dict[str, int] = Field(..., description="Count by status")
    by_type: Dict[str, int] = Field(..., description="Count by type")
    by_platform: Dict[str, int] = Field(..., description="Count by platform")
    total_views: int = Field(0, description="Total views across all content")
    total_engagement: int = Field(0, description="Total engagement across all content")
    average_engagement_rate: float = Field(0.0, description="Average engagement rate")
