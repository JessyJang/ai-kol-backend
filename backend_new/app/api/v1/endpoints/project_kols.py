"""API endpoints for project-KOL associations."""
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.project_kol_list import (
    ProjectKOLCreate,
    ProjectKOLUpdate,
    ProjectKOLResponse,
    ProjectKOLListParams,
    ProjectKOLListResponse,
    BatchReviewRequest
)
from app.services.project_kol_service import ProjectKOLService

router = APIRouter()


@router.post(
    "/projects/{project_id}/kols",
    response_model=ProjectKOLResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add KOL to project"
)
async def add_kol_to_project(
    project_id: int,
    data: ProjectKOLCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a KOL to a project."""
    return await ProjectKOLService.add_kol_to_project(db, project_id, data, current_user.id)


@router.get(
    "/projects/{project_id}/kols",
    response_model=ProjectKOLListResponse,
    summary="List project KOLs"
)
async def list_project_kols(
    project_id: int,
    params: ProjectKOLListParams = Depends(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List KOLs in a project with filtering and pagination."""
    return await ProjectKOLService.list_project_kols(db, project_id, params)


@router.get(
    "/projects/{project_id}/kols/{project_kol_id}",
    response_model=ProjectKOLResponse,
    summary="Get project KOL detail"
)
async def get_project_kol(
    project_id: int,
    project_kol_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get detailed information about a project-KOL association."""
    return await ProjectKOLService.get_project_kol(db, project_id, project_kol_id)


@router.patch(
    "/projects/{project_id}/kols/{project_kol_id}",
    response_model=ProjectKOLResponse,
    summary="Update project KOL"
)
async def update_project_kol(
    project_id: int,
    project_kol_id: int,
    data: ProjectKOLUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a project-KOL association (review/status change)."""
    return await ProjectKOLService.update_project_kol(
        db, project_id, project_kol_id, data, current_user.id
    )


@router.post(
    "/projects/{project_id}/kols/batch-review",
    response_model=List[ProjectKOLResponse],
    summary="Batch review KOLs"
)
async def batch_review_kols(
    project_id: int,
    data: BatchReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Batch review multiple KOLs."""
    return await ProjectKOLService.batch_review_kols(db, project_id, data, current_user.id)


@router.delete(
    "/projects/{project_id}/kols/{project_kol_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove KOL from project"
)
async def remove_kol_from_project(
    project_id: int,
    project_kol_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove a KOL from project."""
    await ProjectKOLService.remove_kol_from_project(db, project_id, project_kol_id)
    return None
