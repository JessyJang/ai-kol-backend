"""Analytics schemas for data analysis and reporting."""
from datetime import date
from typing import Optional, List
from decimal import Decimal

from pydantic import BaseModel, Field


# ============================================================================
# KOL Analytics
# ============================================================================

class KOLPerformanceMetrics(BaseModel):
    """KOL performance metrics over time."""
    kol_id: int
    kol_name: str
    total_collaborations: int
    total_investment: int
    total_revenue: Optional[Decimal] = None
    average_roi: Optional[Decimal] = None
    average_engagement_rate: Optional[Decimal] = None
    average_satisfaction: Optional[float] = None
    platforms: List[str] = Field(default_factory=list)
    best_performing_platform: Optional[str] = None


class KOLTrendData(BaseModel):
    """KOL trend data over time."""
    date: date
    followers: Optional[int] = None
    engagement_rate: Optional[Decimal] = None
    avg_views: Optional[int] = None
    avg_likes: Optional[int] = None


class KOLAnalytics(BaseModel):
    """Comprehensive KOL analytics."""
    kol_id: int
    kol_name: str
    performance: KOLPerformanceMetrics
    trend_data: List[KOLTrendData] = Field(default_factory=list)
    top_contents: List[dict] = Field(default_factory=list, description="Top performing content")


# ============================================================================
# Project Analytics
# ============================================================================

class ProjectPerformanceMetrics(BaseModel):
    """Project performance metrics."""
    project_id: int
    project_name: str
    total_budget: int
    total_spent: int
    budget_utilization: Decimal = Field(description="Percentage of budget used")
    total_collaborations: int
    total_revenue: Optional[Decimal] = None
    overall_roi: Optional[Decimal] = None
    average_engagement_rate: Optional[Decimal] = None
    completion_rate: Decimal = Field(description="Percentage of completed tasks")


class ProjectPlatformBreakdown(BaseModel):
    """Project performance breakdown by platform."""
    platform: str
    collaborations: int
    investment: int
    revenue: Optional[Decimal] = None
    roi: Optional[Decimal] = None
    avg_engagement_rate: Optional[Decimal] = None


class ProjectAnalytics(BaseModel):
    """Comprehensive project analytics."""
    project_id: int
    project_name: str
    performance: ProjectPerformanceMetrics
    platform_breakdown: List[ProjectPlatformBreakdown] = Field(default_factory=list)
    top_kols: List[dict] = Field(default_factory=list, description="Top performing KOLs")
    timeline: List[dict] = Field(default_factory=list, description="Project timeline events")


# ============================================================================
# Platform Analytics
# ============================================================================

class PlatformMetrics(BaseModel):
    """Platform performance metrics."""
    platform: str
    total_collaborations: int
    total_investment: int
    total_revenue: Optional[Decimal] = None
    average_roi: Optional[Decimal] = None
    average_engagement_rate: Optional[Decimal] = None
    average_cpm: Optional[Decimal] = Field(None, description="Cost per mille (thousand views)")
    total_reach: int = Field(default=0, description="Total views across all content")


class PlatformComparison(BaseModel):
    """Comparison across platforms."""
    platforms: List[PlatformMetrics]
    best_roi_platform: Optional[str] = None
    best_engagement_platform: Optional[str] = None
    most_used_platform: Optional[str] = None


# ============================================================================
# Content Analytics
# ============================================================================

class ContentPerformanceMetrics(BaseModel):
    """Content performance metrics."""
    content_id: int
    project_id: int
    content_type: str
    platform: str
    views: Optional[int] = None
    likes: Optional[int] = None
    comments: Optional[int] = None
    shares: Optional[int] = None
    engagement_rate: Optional[Decimal] = None
    virality_score: Optional[Decimal] = Field(None, description="Calculated based on shares/views ratio")


class ContentAnalytics(BaseModel):
    """Content analytics overview."""
    total_contents: int
    avg_engagement_rate: Optional[Decimal] = None
    top_performing: List[ContentPerformanceMetrics] = Field(default_factory=list)
    by_type: dict[str, int] = Field(default_factory=dict, description="Content count by type")
    by_platform: dict[str, int] = Field(default_factory=dict, description="Content count by platform")


# ============================================================================
# Dashboard Overview
# ============================================================================

class DashboardOverview(BaseModel):
    """High-level dashboard overview."""
    # Overall metrics
    total_projects: int
    active_projects: int
    total_kols: int
    total_collaborations: int
    
    # Financial metrics
    total_investment: int
    total_revenue: Optional[Decimal] = None
    overall_roi: Optional[Decimal] = None
    
    # Performance metrics
    avg_engagement_rate: Optional[Decimal] = None
    total_reach: int = Field(default=0, description="Total views across all content")
    
    # Platform distribution
    platform_distribution: dict[str, int] = Field(default_factory=dict)
    
    # Recent activity
    recent_collaborations: int = Field(description="Collaborations in last 30 days")
    recent_tasks_completed: int = Field(description="Tasks completed in last 30 days")


# ============================================================================
# Time-based Analytics
# ============================================================================

class TimeSeriesDataPoint(BaseModel):
    """Single data point in time series."""
    date: date
    value: Decimal
    label: Optional[str] = None


class TimeSeriesAnalytics(BaseModel):
    """Time series analytics data."""
    metric_name: str
    period: str = Field(description="daily, weekly, monthly")
    data_points: List[TimeSeriesDataPoint]
    trend: Optional[str] = Field(None, description="up, down, stable")
    growth_rate: Optional[Decimal] = Field(None, description="Percentage growth")


# ============================================================================
# Filter Parameters
# ============================================================================

class AnalyticsFilter(BaseModel):
    """Common filter parameters for analytics queries."""
    project_id: Optional[int] = None
    kol_id: Optional[int] = None
    platform: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    group_by: Optional[str] = Field(None, description="day, week, month")
