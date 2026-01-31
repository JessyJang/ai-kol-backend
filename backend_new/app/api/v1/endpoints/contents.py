"""Content API endpoints."""
from typing import Optional, Annotated
from fastapi import APIRouter, Depends, Query, Path, Body
from sqlalchemy.ext.asyncio import AsyncSession
import math

from app.core.database import get_db
from app.models.content import ContentType, ContentStatus
from app.schemas.content import (
    ContentCreate,
    ContentUpdate,
    ContentStatusUpdate,
    ContentMetricsUpdate,
    ContentResponse,
    ContentListResponse,
    ContentFilter,
    ContentStatistics,
)
from app.services.content_service import ContentService

router = APIRouter()


@router.post("/", response_model=ContentResponse, status_code=201)
async def create_content(
    content_data: ContentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    # TODO: Add authentication and get current_user_id
    current_user_id: int = 1,  # Mock user ID for now
):
    """Create a new content.

    Args:
        content_data: Content creation data
        db: Database session
        current_user: Current authenticated user

    Returns:
        ContentResponse: Created content
    """
    content = await ContentService.create_content(db, content_data, current_user_id)
    return ContentResponse.from_db_model(content)


@router.get("/", response_model=ContentListResponse)
async def list_contents(
    db: Annotated[AsyncSession, Depends(get_db)],
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    project_kol_id: Optional[int] = Query(None, description="Filter by project_kol ID"),
    kol_id: Optional[int] = Query(None, description="Filter by KOL ID"),
    content_type: Optional[ContentType] = Query(None, description="Filter by content type"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    status: Optional[ContentStatus] = Query(None, description="Filter by status"),
    has_metrics: Optional[bool] = Query(None, description="Filter by whether has metrics"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user_id: int = 1,  # Mock user ID
):
    """List contents with filtering and pagination.

    Args:
        project_id: Filter by project ID
        project_kol_id: Filter by project_kol ID
        kol_id: Filter by KOL ID
        content_type: Filter by content type
        platform: Filter by platform
        status: Filter by status
        has_metrics: Filter by whether has metrics
        page: Page number
        page_size: Items per page
        db: Database session
        current_user: Current authenticated user

    Returns:
        ContentListResponse: Paginated list of contents
    """
    filters = ContentFilter(
        project_id=project_id,
        project_kol_id=project_kol_id,
        kol_id=kol_id,
        content_type=content_type,
        platform=platform,
        status=status,
        has_metrics=has_metrics,
    )

    contents, total = await ContentService.list_contents(db, filters, page, page_size)
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return ContentListResponse(
        items=[ContentResponse.from_db_model(c) for c in contents],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{content_id}", response_model=ContentResponse)
async def get_content(
    db: Annotated[AsyncSession, Depends(get_db)],
    content_id: int = Path(..., ge=1, description="Content ID"),
    current_user_id: int = 1,
):
    """Get content by ID.

    Args:
        content_id: Content ID
        db: Database session
        current_user: Current authenticated user

    Returns:
        ContentResponse: Content details
    """
    content = await ContentService.get_content(db, content_id)
    return ContentResponse.from_db_model(content)


@router.patch("/{content_id}", response_model=ContentResponse)
async def update_content(
    db: Annotated[AsyncSession, Depends(get_db)],
    content_id: int = Path(..., ge=1, description="Content ID"),
    content_data: ContentUpdate = Body(...),
    current_user_id: int = 1,
):
    """Update content.

    Args:
        content_id: Content ID
        content_data: Content update data
        db: Database session
        current_user: Current authenticated user

    Returns:
        ContentResponse: Updated content
    """
    content = await ContentService.update_content(db, content_id, content_data)
    return ContentResponse.from_db_model(content)


@router.patch("/{content_id}/status", response_model=ContentResponse)
async def update_content_status(
    db: Annotated[AsyncSession, Depends(get_db)],
    content_id: int = Path(..., ge=1, description="Content ID"),
    status_data: ContentStatusUpdate = Body(...),
    current_user_id: int = 1,
):
    """Update content status.

    Args:
        content_id: Content ID
        status_data: Status update data
        db: Database session
        current_user_id: Current user ID

    Returns:
        ContentResponse: Updated content
    """
    content = await ContentService.update_content_status(
        db, content_id, status_data, current_user_id
    )
    return ContentResponse.from_db_model(content)


@router.patch("/{content_id}/metrics", response_model=ContentResponse)
async def update_content_metrics(
    db: Annotated[AsyncSession, Depends(get_db)],
    content_id: int = Path(..., ge=1, description="Content ID"),
    metrics_data: ContentMetricsUpdate = Body(...),
    current_user_id: int = 1,
):
    """Update content metrics.

    Args:
        content_id: Content ID
        metrics_data: Metrics update data
        db: Database session
        current_user: Current authenticated user

    Returns:
        ContentResponse: Updated content
    """
    content = await ContentService.update_content_metrics(db, content_id, metrics_data)
    return ContentResponse.from_db_model(content)


@router.delete("/{content_id}", status_code=204)
async def delete_content(
    db: Annotated[AsyncSession, Depends(get_db)],
    content_id: int = Path(..., ge=1, description="Content ID"),
    current_user_id: int = 1,
):
    """Delete content.

    Args:
        content_id: Content ID
        db: Database session
        current_user: Current authenticated user

    Returns:
        None
    """
    await ContentService.delete_content(db, content_id)


@router.get("/statistics/overview", response_model=ContentStatistics)
async def get_content_statistics(
    db: Annotated[AsyncSession, Depends(get_db)],
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    kol_id: Optional[int] = Query(None, description="Filter by KOL ID"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    current_user_id: int = 1,
):
    """Get content statistics.

    Args:
        project_id: Filter by project ID
        kol_id: Filter by KOL ID
        platform: Filter by platform
        db: Database session
        current_user: Current authenticated user

    Returns:
        ContentStatistics: Content statistics
    """
    filters = ContentFilter(
        project_id=project_id,
        kol_id=kol_id,
        platform=platform,
    )

    return await ContentService.get_content_statistics(db, filters)
