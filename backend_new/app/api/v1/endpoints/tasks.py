"""Task management endpoints."""
from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import NotFoundException
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskStatusUpdate,
    TaskResponse,
    TaskListParams,
    TaskListResponse,
    TaskStatistics,
)
from app.services.task_service import TaskService
from app.models.task import TaskType, TaskStatus, TaskPriority

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
async def create_task(
    task_data: TaskCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    # TODO: Add authentication and get current_user_id
    current_user_id: int = 1,  # Mock user ID for now
) -> TaskResponse:
    """Create a new task for a project."""
    task = await TaskService.create_task(db, task_data, current_user_id)
    return TaskResponse.model_validate(task)


@router.get(
    "",
    response_model=TaskListResponse,
    summary="List tasks with filtering",
)
async def list_tasks(
    db: Annotated[AsyncSession, Depends(get_db)],
    project_id: Annotated[int | None, Query(description="Filter by project ID")] = None,
    project_kol_id: Annotated[
        int | None, Query(description="Filter by project-KOL ID")
    ] = None,
    task_type: Annotated[TaskType | None, Query(description="Filter by task type")] = None,
    status_filter: Annotated[
        TaskStatus | None, Query(alias="status", description="Filter by status")
    ] = None,
    priority: Annotated[TaskPriority | None, Query(description="Filter by priority")] = None,
    assignee_id: Annotated[int | None, Query(description="Filter by assignee")] = None,
    creator_id: Annotated[int | None, Query(description="Filter by creator")] = None,
    overdue_only: Annotated[
        bool, Query(description="Show only overdue tasks")
    ] = False,
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    page_size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 20,
) -> TaskListResponse:
    """List tasks with filtering and pagination."""
    params = TaskListParams(
        project_id=project_id,
        project_kol_id=project_kol_id,
        task_type=task_type,
        status=status_filter,
        priority=priority,
        assignee_id=assignee_id,
        creator_id=creator_id,
        overdue_only=overdue_only,
        page=page,
        page_size=page_size,
    )

    tasks, total = await TaskService.list_tasks(db, params)
    total_pages = (total + page_size - 1) // page_size

    return TaskListResponse(
        items=[TaskResponse.model_validate(task) for task in tasks],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get task by ID",
)
async def get_task(
    task_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskResponse:
    """Get task details by ID."""
    task = await TaskService.get_task(db, task_id)
    if not task:
        raise NotFoundException(f"Task with id {task_id} not found")
    return TaskResponse.model_validate(task)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update task",
)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskResponse:
    """Update task information."""
    task = await TaskService.update_task(db, task_id, task_data)
    return TaskResponse.model_validate(task)


@router.patch(
    "/{task_id}/status",
    response_model=TaskResponse,
    summary="Update task status",
)
async def update_task_status(
    task_id: int,
    status_data: TaskStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskResponse:
    """Update task status and add optional notes."""
    task = await TaskService.update_task_status(db, task_id, status_data)
    return TaskResponse.model_validate(task)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete task",
)
async def delete_task(
    task_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """Delete a task."""
    await TaskService.delete_task(db, task_id)


@router.get(
    "/statistics/overview",
    response_model=TaskStatistics,
    summary="Get task statistics",
)
async def get_task_statistics(
    db: Annotated[AsyncSession, Depends(get_db)],
    project_id: Annotated[
        int | None, Query(description="Filter statistics by project ID")
    ] = None,
) -> TaskStatistics:
    """Get task statistics, optionally filtered by project."""
    return await TaskService.get_task_statistics(db, project_id)
