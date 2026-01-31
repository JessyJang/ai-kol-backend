"""ProjectKOLList schemas for API requests and responses."""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.project_kol_list import KOLSource, AIRecommendation, KOLStatus


class ProjectKOLBase(BaseModel):
    """Base schema for project-KOL association."""
    kol_id: int = Field(..., description="KOL ID")
    platform_account_id: Optional[int] = Field(None, description="Specific platform account ID")
    source: KOLSource = Field(..., description="Source of KOL submission")
    supplier_id: Optional[int] = Field(None, description="Supplier ID if source is supplier")


class ProjectKOLCreate(ProjectKOLBase):
    """Schema for adding a KOL to project."""
    ai_score: Optional[int] = Field(None, ge=0, le=100, description="AI matching score")
    ai_recommendation: Optional[AIRecommendation] = Field(None, description="AI recommendation")
    ai_reasoning: Optional[str] = Field(None, description="AI's reasoning")


class ProjectKOLUpdate(BaseModel):
    """Schema for updating project-KOL association."""
    status: Optional[KOLStatus] = Field(None, description="Update status")
    rejected_reason: Optional[str] = Field(None, description="Reason for rejection")
    internal_notes: Optional[str] = Field(None, description="Internal notes")
    platform_account_id: Optional[int] = Field(None, description="Update platform account")


class ProjectKOLResponse(ProjectKOLBase):
    """Schema for project-KOL response."""
    id: int
    project_id: int
    status: KOLStatus
    ai_score: Optional[int]
    ai_recommendation: Optional[AIRecommendation]
    ai_reasoning: Optional[str]
    decision_maker: Optional[int]
    rejected_reason: Optional[str]
    internal_notes: Optional[str]
    submitted_at: datetime
    reviewed_at: Optional[datetime]

    class Config:
        from_attributes = True


class ProjectKOLListParams(BaseModel):
    """Parameters for filtering project-KOL list."""
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")
    status: Optional[KOLStatus] = Field(None, description="Filter by status")
    source: Optional[KOLSource] = Field(None, description="Filter by source")
    ai_recommendation: Optional[AIRecommendation] = Field(None, description="Filter by AI recommendation")
    sort_by: str = Field("submitted_at", description="Sort field")
    sort_order: str = Field("desc", description="Sort order: asc or desc")


class ProjectKOLListResponse(BaseModel):
    """Paginated project-KOL list response."""
    items: List[ProjectKOLResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class BatchReviewRequest(BaseModel):
    """Schema for batch reviewing KOLs."""
    kol_ids: List[int] = Field(..., min_length=1, description="List of project_kol_list IDs")
    status: KOLStatus = Field(..., description="New status for all KOLs")
    rejected_reason: Optional[str] = Field(None, description="Reason if rejecting")
    internal_notes: Optional[str] = Field(None, description="Internal notes")
