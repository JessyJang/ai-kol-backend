"""Collaboration API endpoints."""
from typing import Optional
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.collaboration import (
    CollaborationCreate,
    CollaborationUpdate,
    CollaborationMetricsUpdate,
    CollaborationReviewCreate,
    CollaborationResponse,
    CollaborationListResponse,
    CollaborationFilter,
    CollaborationStatistics,
)
from app.services.collaboration_service import CollaborationService

router = APIRouter(prefix="/collaborations", tags=["collaborations"])


@router.post("/", response_model=CollaborationResponse, status_code=status.HTTP_201_CREATED)
async def create_collaboration(
    collaboration_data: CollaborationCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new collaboration record."""
    collaboration = await CollaborationService.create_collaboration(db, collaboration_data)
    return collaboration


@router.get("/{collaboration_id}", response_model=CollaborationResponse)
async def get_collaboration(
    collaboration_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get collaboration by ID."""
    collaboration = await CollaborationService.get_collaboration(db, collaboration_id)
    return collaboration


@router.get("/", response_model=CollaborationListResponse)
async def list_collaborations(
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    kol_id: Optional[int] = Query(None, description="Filter by KOL ID"),
    supplier_id: Optional[int] = Query(None, description="Filter by supplier ID"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    cooperation_type: Optional[str] = Query(None, description="Filter by cooperation type"),
    min_roi: Optional[Decimal] = Query(None, description="Minimum ROI percentage"),
    max_roi: Optional[Decimal] = Query(None, description="Maximum ROI percentage"),
    min_rating: Optional[int] = Query(None, ge=1, le=5, description="Minimum overall satisfaction rating"),
    published_after: Optional[date] = Query(None, description="Published after this date"),
    published_before: Optional[date] = Query(None, description="Published before this date"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """List collaborations with optional filters and pagination."""
    filters = CollaborationFilter(
        project_id=project_id,
        kol_id=kol_id,
        supplier_id=supplier_id,
        platform=platform,
        cooperation_type=cooperation_type,
        min_roi=min_roi,
        max_roi=max_roi,
        min_rating=min_rating,
        published_after=published_after,
        published_before=published_before,
    )
    
    skip = (page - 1) * page_size
    collaborations, total = await CollaborationService.list_collaborations(
        db, filters=filters, skip=skip, limit=page_size
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return CollaborationListResponse(
        items=collaborations,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.patch("/{collaboration_id}", response_model=CollaborationResponse)
async def update_collaboration(
    collaboration_id: int,
    update_data: CollaborationUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update collaboration basic information."""
    collaboration = await CollaborationService.update_collaboration(
        db, collaboration_id, update_data
    )
    return collaboration


@router.patch("/{collaboration_id}/metrics", response_model=CollaborationResponse)
async def update_collaboration_metrics(
    collaboration_id: int,
    metrics_data: CollaborationMetricsUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update collaboration performance metrics.
    
    Automatically calculates engagement_rate and ROI based on provided data.
    """
    collaboration = await CollaborationService.update_metrics(
        db, collaboration_id, metrics_data
    )
    return collaboration


@router.post("/{collaboration_id}/review", response_model=CollaborationResponse)
async def create_collaboration_review(
    collaboration_id: int,
    review_data: CollaborationReviewCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create or update collaboration review and ratings."""
    collaboration = await CollaborationService.create_review(
        db, collaboration_id, review_data
    )
    return collaboration


@router.delete("/{collaboration_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_collaboration(
    collaboration_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a collaboration record."""
    await CollaborationService.delete_collaboration(db, collaboration_id)
    return None


@router.get("/statistics/overview", response_model=CollaborationStatistics)
async def get_collaboration_statistics(
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    kol_id: Optional[int] = Query(None, description="Filter by KOL ID"),
    supplier_id: Optional[int] = Query(None, description="Filter by supplier ID"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    cooperation_type: Optional[str] = Query(None, description="Filter by cooperation type"),
    published_after: Optional[date] = Query(None, description="Published after this date"),
    published_before: Optional[date] = Query(None, description="Published before this date"),
    db: AsyncSession = Depends(get_db),
):
    """Get collaboration statistics with optional filters.
    
    Returns:
    - Total collaborations and investment
    - Average ROI and engagement rates
    - Platform distribution
    - Top performing KOLs
    """
    filters = CollaborationFilter(
        project_id=project_id,
        kol_id=kol_id,
        supplier_id=supplier_id,
        platform=platform,
        cooperation_type=cooperation_type,
        published_after=published_after,
        published_before=published_before,
    )
    
    statistics = await CollaborationService.get_statistics(db, filters=filters)
    return statistics
