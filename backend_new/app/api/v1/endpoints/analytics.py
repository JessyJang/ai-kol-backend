"""Analytics API endpoints."""
from typing import Optional
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.analytics import (
    KOLAnalytics,
    ProjectAnalytics,
    PlatformComparison,
    DashboardOverview,
    AnalyticsFilter,
)
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard", response_model=DashboardOverview)
async def get_dashboard_overview(
    db: AsyncSession = Depends(get_db),
):
    """Get high-level dashboard overview with key metrics.
    
    Returns:
    - Total projects, KOLs, collaborations
    - Financial metrics (investment, revenue, ROI)
    - Performance metrics (engagement, reach)
    - Platform distribution
    - Recent activity summary
    """
    overview = await AnalyticsService.get_dashboard_overview(db)
    return overview


@router.get("/kol/{kol_id}", response_model=KOLAnalytics)
async def get_kol_analytics(
    kol_id: int,
    project_id: Optional[int] = Query(None, description="Filter by project"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    start_date: Optional[date] = Query(None, description="Start date for analysis"),
    end_date: Optional[date] = Query(None, description="End date for analysis"),
    db: AsyncSession = Depends(get_db),
):
    """Get comprehensive analytics for a specific KOL.
    
    Includes:
    - Performance metrics (ROI, engagement, satisfaction)
    - Platform breakdown
    - Top performing content
    - Trend data over time
    """
    filters = AnalyticsFilter(
        project_id=project_id,
        platform=platform,
        start_date=start_date,
        end_date=end_date,
    )
    
    analytics = await AnalyticsService.get_kol_analytics(db, kol_id, filters)
    return analytics


@router.get("/project/{project_id}", response_model=ProjectAnalytics)
async def get_project_analytics(
    project_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get comprehensive analytics for a specific project.
    
    Includes:
    - Budget utilization and financial performance
    - Platform breakdown
    - Top performing KOLs
    - Task completion rate
    - Timeline of activities
    """
    analytics = await AnalyticsService.get_project_analytics(db, project_id)
    return analytics


@router.get("/platforms/comparison", response_model=PlatformComparison)
async def get_platform_comparison(
    project_id: Optional[int] = Query(None, description="Filter by project"),
    kol_id: Optional[int] = Query(None, description="Filter by KOL"),
    start_date: Optional[date] = Query(None, description="Start date for comparison"),
    end_date: Optional[date] = Query(None, description="End date for comparison"),
    db: AsyncSession = Depends(get_db),
):
    """Compare performance across different platforms.
    
    Returns:
    - Metrics for each platform (ROI, engagement, CPM)
    - Best performing platforms by different metrics
    - Platform usage statistics
    """
    filters = AnalyticsFilter(
        project_id=project_id,
        kol_id=kol_id,
        start_date=start_date,
        end_date=end_date,
    )
    
    comparison = await AnalyticsService.get_platform_comparison(db, filters)
    return comparison
