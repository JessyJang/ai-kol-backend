"""Project schemas for API requests and responses."""
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from pydantic import BaseModel, Field, field_validator
from app.models.project import ProjectType, ProjectStatus


class ProjectBase(BaseModel):
    """Base project schema with common fields."""
    name: str = Field(..., min_length=1, max_length=200, description="Project name")
    type: ProjectType = Field(..., description="Project type")
    platforms: List[str] = Field(..., min_length=1, description="Target platforms")
    budget_min: Optional[int] = Field(None, ge=0, description="Minimum budget in CNY")
    budget_max: Optional[int] = Field(None, ge=0, description="Maximum budget in CNY")
    target_audience: Optional[Dict[str, Any]] = Field(None, description="Target audience details")
    content_requirements: Optional[str] = Field(None, description="Content requirements")
    start_date: Optional[date] = Field(None, description="Project start date")
    deadline: Optional[date] = Field(None, description="Project deadline")
    success_criteria: Optional[Dict[str, Any]] = Field(None, description="Success criteria metrics")

    @field_validator('budget_max')
    @classmethod
    def validate_budget(cls, v, info):
        """Validate that max budget >= min budget."""
        if v is not None and info.data.get('budget_min') is not None:
            if v < info.data['budget_min']:
                raise ValueError('budget_max must be >= budget_min')
        return v

    @field_validator('deadline')
    @classmethod
    def validate_deadline(cls, v, info):
        """Validate that deadline is after start date."""
        if v is not None and info.data.get('start_date') is not None:
            if v < info.data['start_date']:
                raise ValueError('deadline must be after start_date')
        return v


class ProjectCreate(ProjectBase):
    """Schema for creating a new project."""
    status: Optional[ProjectStatus] = Field(ProjectStatus.DRAFT, description="Initial project status")


class ProjectUpdate(BaseModel):
    """Schema for updating a project (all fields optional)."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    type: Optional[ProjectType] = None
    platforms: Optional[List[str]] = Field(None, min_length=1)
    budget_min: Optional[int] = Field(None, ge=0)
    budget_max: Optional[int] = Field(None, ge=0)
    target_audience: Optional[Dict[str, Any]] = None
    content_requirements: Optional[str] = None
    start_date: Optional[date] = None
    deadline: Optional[date] = None
    success_criteria: Optional[Dict[str, Any]] = None
    status: Optional[ProjectStatus] = None


class ProjectResponse(ProjectBase):
    """Schema for project response."""
    id: int
    status: ProjectStatus
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectStats(BaseModel):
    """Project statistics."""
    total_kols: int = Field(0, description="Total number of KOLs in project")
    kols_by_status: Dict[str, int] = Field(default_factory=dict, description="KOL count by status")
    total_tasks: int = Field(0, description="Total number of tasks")
    tasks_by_status: Dict[str, int] = Field(default_factory=dict, description="Task count by status")
    completed_tasks: int = Field(0, description="Number of completed tasks")
    total_spent: int = Field(0, description="Total budget spent in CNY")
    estimated_total: int = Field(0, description="Estimated total cost in CNY")
    total_exposure: int = Field(0, description="Total exposure/views")
    total_engagement: int = Field(0, description="Total engagement (likes, comments, shares)")


class ProjectDetailResponse(ProjectResponse):
    """Detailed project response with statistics."""
    stats: ProjectStats


class ProjectListParams(BaseModel):
    """Parameters for filtering and paginating project list."""
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")
    status: Optional[ProjectStatus] = Field(None, description="Filter by status")
    type: Optional[ProjectType] = Field(None, description="Filter by type")
    platform: Optional[str] = Field(None, description="Filter by platform")
    search: Optional[str] = Field(None, description="Search in project name")
    created_by: Optional[int] = Field(None, description="Filter by creator user ID")
    sort_by: str = Field("created_at", description="Sort field")
    sort_order: str = Field("desc", description="Sort order: asc or desc")


class ProjectListResponse(BaseModel):
    """Paginated project list response."""
    items: List[ProjectResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
