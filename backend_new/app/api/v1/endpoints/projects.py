"""Project API endpoints."""
from typing import List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.services.project_service import ProjectService
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectDetailResponse,
    ProjectListParams,
    ProjectListResponse,
    ProjectStats,
)
from app.models.project import ProjectStatus, ProjectType
from app.core.exceptions import AppException
from fastapi.responses import JSONResponse

router = APIRouter()


@router.post(
    "/",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description="Create a new marketing project with the provided information.",
)
async def create_project(
    project_data: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new project."""
    try:
        project = await ProjectService.create_project(
            db, project_data, current_user.id
        )
        return project
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details},
        )


@router.get(
    "/",
    response_model=ProjectListResponse,
    summary="Get project list",
    description="Get a paginated and filtered list of projects with sorting options.",
)
async def get_project_list(
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    status: ProjectStatus = Query(default=None, description="Filter by status"),
    type: ProjectType = Query(default=None, description="Filter by type"),
    platform: str = Query(default=None, description="Filter by platform"),
    search: str = Query(default=None, description="Search in project name"),
    created_by: int = Query(default=None, description="Filter by creator user ID"),
    sort_by: str = Query(default="created_at", description="Sort field"),
    sort_order: str = Query(default="desc", description="Sort order: asc or desc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get paginated project list with filters."""
    try:
        params = ProjectListParams(
            page=page,
            page_size=page_size,
            status=status,
            type=type,
            platform=platform,
            search=search,
            created_by=created_by,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        projects, total = await ProjectService.get_project_list(db, params)
        total_pages = (total + page_size - 1) // page_size

        return ProjectListResponse(
            items=projects,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details},
        )


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Get project by ID",
    description="Get detailed information about a specific project.",
)
async def get_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get project by ID."""
    try:
        project = await ProjectService.get_project(db, project_id)
        return project
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details},
        )


@router.get(
    "/{project_id}/detail",
    response_model=ProjectDetailResponse,
    summary="Get project with statistics",
    description="Get detailed information about a project including performance statistics.",
)
async def get_project_detail(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get project with statistics."""
    try:
        project = await ProjectService.get_project(db, project_id)
        stats = await ProjectService.get_project_stats(db, project_id)
        # Convert project to dict using from_orm (Pydantic V1)
        project_data = ProjectResponse.from_orm(project)
        return ProjectDetailResponse(**project_data.dict(), stats=stats)
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details},
        )


@router.put(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Update project",
    description="Update project information. All fields are optional.",
)
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update project."""
    try:
        project = await ProjectService.update_project(db, project_id, project_data)
        return project
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details},
        )


@router.patch(
    "/{project_id}/status",
    response_model=ProjectResponse,
    summary="Update project status",
    description="Update project status.",
)
async def update_project_status(
    project_id: int,
    status: ProjectStatus = Query(..., description="New project status"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update project status."""
    try:
        project = await ProjectService.update_project_status(db, project_id, status)
        return project
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details},
        )


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project",
    description="Delete a project. This will also delete all related tasks and content.",
)
async def delete_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete project."""
    try:
        await ProjectService.delete_project(db, project_id)
        return None
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details},
        )


@router.get(
    "/{project_id}/stats",
    response_model=ProjectStats,
    summary="Get project statistics",
    description="Get performance statistics for a specific project.",
)
async def get_project_stats(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get project statistics."""
    try:
        stats = await ProjectService.get_project_stats(db, project_id)
        return stats
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details},
        )
