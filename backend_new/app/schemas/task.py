"""Task schemas for API validation."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator

from app.models.task import TaskType, TaskStatus, TaskPriority


class TaskBase(BaseModel):
    """Base schema for task."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, description="Detailed task description")
    task_type: TaskType = Field(..., description="Type of task")
    priority: TaskPriority = Field(TaskPriority.MEDIUM, description="Task priority level")
    project_kol_id: Optional[int] = Field(None, description="Related project-KOL association ID")
    assignee_id: Optional[int] = Field(None, description="User ID of assignee")
    due_date: Optional[datetime] = Field(None, description="Task due date")
    notes: Optional[str] = Field(None, description="Additional notes")


class TaskCreate(TaskBase):
    """Schema for creating a new task."""
    project_id: int = Field(..., description="Project ID this task belongs to")


class TaskUpdate(BaseModel):
    """Schema for updating an existing task."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    task_type: Optional[TaskType] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    assignee_id: Optional[int] = None
    due_date: Optional[datetime] = None
    progress: Optional[int] = Field(None, ge=0, le=100, description="Task progress (0-100)")
    notes: Optional[str] = None

    @field_validator('progress')
    @classmethod
    def validate_progress(cls, v: Optional[int]) -> Optional[int]:
        """Validate progress is between 0 and 100."""
        if v is not None and (v < 0 or v > 100):
            raise ValueError('Progress must be between 0 and 100')
        return v


class TaskStatusUpdate(BaseModel):
    """Schema for updating task status."""
    status: TaskStatus = Field(..., description="New task status")
    notes: Optional[str] = Field(None, description="Optional notes about status change")


class TaskResponse(TaskBase):
    """Schema for task response."""
    id: int
    project_id: int
    status: TaskStatus
    progress: int
    creator_id: int
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskListParams(BaseModel):
    """Schema for task list query parameters."""
    project_id: Optional[int] = Field(None, description="Filter by project ID")
    project_kol_id: Optional[int] = Field(None, description="Filter by project-KOL ID")
    task_type: Optional[TaskType] = Field(None, description="Filter by task type")
    status: Optional[TaskStatus] = Field(None, description="Filter by status")
    priority: Optional[TaskPriority] = Field(None, description="Filter by priority")
    assignee_id: Optional[int] = Field(None, description="Filter by assignee")
    creator_id: Optional[int] = Field(None, description="Filter by creator")
    overdue_only: bool = Field(False, description="Show only overdue tasks")
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")


class TaskListResponse(BaseModel):
    """Schema for paginated task list response."""
    items: list[TaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class TaskStatistics(BaseModel):
    """Schema for task statistics."""
    total_tasks: int
    pending: int
    in_progress: int
    completed: int
    cancelled: int
    overdue: int
    by_type: dict[str, int] = Field(default_factory=dict, description="Tasks grouped by type")
    by_priority: dict[str, int] = Field(default_factory=dict, description="Tasks grouped by priority")
