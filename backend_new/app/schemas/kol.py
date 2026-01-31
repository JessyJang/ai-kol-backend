"""KOL schemas for API validation and serialization."""
from datetime import datetime
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator
from enum import Enum


class PlatformType(str, Enum):
    """Social media platform types."""
    XIAOHONGSHU = "xiaohongshu"
    DOUYIN = "douyin"
    BILIBILI = "bilibili"
    ZHIHU = "zhihu"


class ContentStyle(str, Enum):
    """Content style types."""
    REVIEW = "review"
    STORY = "story"
    DAILY = "daily"
    TUTORIAL = "tutorial"


class KOLBase(BaseModel):
    """Base KOL schema with common fields."""
    name: str = Field(..., min_length=1, max_length=100, description="KOL name")
    primary_platform: PlatformType = Field(..., description="Primary social media platform")
    bio: Optional[str] = Field(None, description="Personal introduction")
    tags: List[str] = Field(default_factory=list, description="KOL tags like ['beauty', 'review']")
    content_style: Optional[ContentStyle] = Field(None, description="Content style")
    commercial_degree: Optional[int] = Field(None, ge=0, le=10, description="Commercialization level 0-10")
    risk_flags: List[str] = Field(default_factory=list, description="Risk flags")

    @field_validator('tags', 'risk_flags')
    @classmethod
    def validate_list_length(cls, v):
        if v and len(v) > 20:
            raise ValueError('Maximum 20 items allowed')
        return v


class KOLCreate(KOLBase):
    """Schema for creating a new KOL."""
    pass


class KOLUpdate(BaseModel):
    """Schema for updating a KOL (all fields optional)."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    primary_platform: Optional[PlatformType] = None
    bio: Optional[str] = None
    tags: Optional[List[str]] = None
    content_style: Optional[ContentStyle] = None
    commercial_degree: Optional[int] = Field(None, ge=0, le=10)
    risk_flags: Optional[List[str]] = None
    overall_rating: Optional[Decimal] = Field(None, ge=0, le=5, description="Rating 0.0-5.0")
    is_blacklisted: Optional[bool] = None
    blacklist_reason: Optional[str] = None

    @field_validator('tags', 'risk_flags')
    @classmethod
    def validate_list_length(cls, v):
        if v and len(v) > 20:
            raise ValueError('Maximum 20 items allowed')
        return v


class KOLStats(BaseModel):
    """KOL statistics."""
    collaboration_count: int = Field(default=0, description="Number of collaborations")
    avg_roi: Optional[Decimal] = Field(None, description="Average ROI")
    overall_rating: Decimal = Field(default=Decimal('0.0'), description="Overall rating 0.0-5.0")
    total_platform_accounts: int = Field(default=0, description="Number of platform accounts")


class KOLResponse(BaseModel):
    """Schema for KOL response."""
    id: int = Field(..., description="KOL ID")
    name: str
    primary_platform: PlatformType
    bio: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    content_style: Optional[ContentStyle] = None
    commercial_degree: Optional[int] = None
    risk_flags: List[str] = Field(default_factory=list)
    overall_rating: Decimal = Field(default=Decimal('0.0'))
    collaboration_count: int = Field(default=0)
    avg_roi: Optional[Decimal] = None
    is_blacklisted: bool = Field(default=False)
    blacklist_reason: Optional[str] = None
    first_seen_at: datetime
    last_updated_at: datetime

    class Config:
        from_attributes = True


class KOLDetailResponse(KOLResponse):
    """Schema for detailed KOL response with statistics."""
    stats: KOLStats = Field(default_factory=KOLStats, description="KOL statistics")


class KOLListParams(BaseModel):
    """Schema for KOL list query parameters."""
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    platform: Optional[PlatformType] = Field(None, description="Filter by primary platform")
    search: Optional[str] = Field(None, max_length=100, description="Search by name or bio")
    sort_by: Optional[str] = Field(default="first_seen_at", description="Sort field")
    sort_order: Optional[str] = Field(default="desc", description="Sort order: asc or desc")
    is_blacklisted: Optional[bool] = Field(None, description="Filter by blacklist status")


class KOLListResponse(BaseModel):
    """Schema for paginated KOL list response."""
    items: List[KOLResponse] = Field(..., description="List of KOLs")
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page")
    page_size: int = Field(..., description="Items per page")
    total_pages: int = Field(..., description="Total number of pages")
