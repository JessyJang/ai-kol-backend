"""Collaboration schemas."""
from datetime import date, datetime
from typing import Optional
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict


# ============================================================================
# Request Schemas
# ============================================================================

class CollaborationCreate(BaseModel):
    """Schema for creating a new collaboration record."""
    project_id: int = Field(..., description="Project ID")
    kol_id: int = Field(..., description="KOL ID")
    supplier_id: Optional[int] = Field(None, description="Supplier ID if applicable")
    cooperation_type: str = Field(..., description="Type of cooperation (soft_placement, hard_ad, custom_content)")
    final_price: int = Field(..., gt=0, description="Final negotiated price in CNY")
    platform: str = Field(..., description="Platform where content was published")
    content_url: Optional[str] = Field(None, description="URL to the published content")
    published_at: date = Field(..., description="Publication date")


class CollaborationUpdate(BaseModel):
    """Schema for updating collaboration basic information."""
    cooperation_type: Optional[str] = None
    final_price: Optional[int] = Field(None, gt=0)
    platform: Optional[str] = None
    content_url: Optional[str] = None
    published_at: Optional[date] = None


class CollaborationMetricsUpdate(BaseModel):
    """Schema for updating collaboration performance metrics."""
    views: Optional[int] = Field(None, ge=0)
    likes: Optional[int] = Field(None, ge=0)
    comments: Optional[int] = Field(None, ge=0)
    shares: Optional[int] = Field(None, ge=0)
    clicks: Optional[int] = Field(None, ge=0)
    conversions: Optional[int] = Field(None, ge=0)
    revenue: Optional[Decimal] = Field(None, ge=0)


class CollaborationReviewCreate(BaseModel):
    """Schema for creating/updating collaboration review."""
    content_quality_rating: int = Field(..., ge=1, le=5, description="Content quality rating (1-5)")
    execution_rating: int = Field(..., ge=1, le=5, description="Execution/cooperation smoothness (1-5)")
    audience_feedback_rating: int = Field(..., ge=1, le=5, description="Audience reaction rating (1-5)")
    overall_satisfaction: int = Field(..., ge=1, le=5, description="Overall satisfaction (1-5)")
    review_text: Optional[str] = Field(None, description="Written review text")


class CollaborationFilter(BaseModel):
    """Schema for filtering collaborations."""
    project_id: Optional[int] = None
    kol_id: Optional[int] = None
    supplier_id: Optional[int] = None
    platform: Optional[str] = None
    cooperation_type: Optional[str] = None
    min_roi: Optional[Decimal] = None
    max_roi: Optional[Decimal] = None
    min_rating: Optional[int] = Field(None, ge=1, le=5)
    published_after: Optional[date] = None
    published_before: Optional[date] = None


# ============================================================================
# Response Schemas
# ============================================================================

class CollaborationResponse(BaseModel):
    """Schema for collaboration response."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    kol_id: int
    supplier_id: Optional[int]
    
    # Basic Information
    cooperation_type: str
    final_price: int
    platform: str
    content_url: Optional[str]
    published_at: date
    
    # Performance Metrics
    views: Optional[int] = None
    likes: Optional[int] = None
    comments: Optional[int] = None
    shares: Optional[int] = None
    engagement_rate: Optional[Decimal] = None
    
    # Conversion Data
    clicks: Optional[int] = None
    conversions: Optional[int] = None
    revenue: Optional[Decimal] = None
    roi: Optional[Decimal] = None
    
    # Review
    content_quality_rating: Optional[int] = None
    execution_rating: Optional[int] = None
    audience_feedback_rating: Optional[int] = None
    overall_satisfaction: Optional[int] = None
    review_text: Optional[str] = None
    
    # Timestamps
    created_at: datetime
    updated_at: datetime


class CollaborationStatistics(BaseModel):
    """Schema for collaboration statistics."""
    total_collaborations: int
    total_investment: int  # Total money spent
    total_revenue: Optional[Decimal] = None
    average_roi: Optional[Decimal] = None
    average_engagement_rate: Optional[Decimal] = None
    average_overall_satisfaction: Optional[float] = None
    
    # Platform breakdown
    by_platform: dict[str, int] = Field(default_factory=dict)
    
    # Top performers
    top_kols_by_roi: list[dict] = Field(default_factory=list)
    top_kols_by_engagement: list[dict] = Field(default_factory=list)


class CollaborationListResponse(BaseModel):
    """Schema for paginated collaboration list."""
    items: list[CollaborationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
