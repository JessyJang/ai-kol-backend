"""Analytics service for data analysis and reporting."""
from datetime import datetime, timedelta
from typing import Optional, List
from decimal import Decimal
from collections import defaultdict

from sqlalchemy import select, func, and_, or_, desc, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project
from app.models.kol import KOL
from app.models.collaboration import Collaboration
from app.models.content import Content
from app.models.task import Task
from app.schemas.analytics import (
    KOLPerformanceMetrics,
    KOLAnalytics,
    ProjectPerformanceMetrics,
    ProjectPlatformBreakdown,
    ProjectAnalytics,
    PlatformMetrics,
    PlatformComparison,
    ContentAnalytics,
    ContentPerformanceMetrics,
    DashboardOverview,
    TimeSeriesAnalytics,
    TimeSeriesDataPoint,
    AnalyticsFilter,
)


class AnalyticsService:
    """Service for analytics and reporting."""

    @staticmethod
    async def get_kol_analytics(
        db: AsyncSession, kol_id: int, filters: Optional[AnalyticsFilter] = None
    ) -> KOLAnalytics:
        """Get comprehensive analytics for a KOL."""
        kol = await db.get(KOL, kol_id)
        if not kol:
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"KOL {kol_id} not found"
            )
        
        # Build query for collaborations
        query = select(Collaboration).where(Collaboration.kol_id == kol_id)
        
        if filters:
            conditions = []
            if filters.project_id:
                conditions.append(Collaboration.project_id == filters.project_id)
            if filters.platform:
                conditions.append(Collaboration.platform == filters.platform)
            if filters.start_date:
                conditions.append(Collaboration.published_at >= filters.start_date)
            if filters.end_date:
                conditions.append(Collaboration.published_at <= filters.end_date)
            
            if conditions:
                query = query.where(and_(*conditions))
        
        result = await db.execute(query)
        collaborations = result.scalars().all()
        
        # Calculate performance metrics
        total_investment = sum(c.final_price for c in collaborations)
        total_revenue = sum(c.revenue for c in collaborations if c.revenue)
        
        roi_values = [c.roi for c in collaborations if c.roi is not None]
        avg_roi = sum(roi_values) / len(roi_values) if roi_values else None
        
        engagement_values = [c.engagement_rate for c in collaborations if c.engagement_rate is not None]
        avg_engagement = sum(engagement_values) / len(engagement_values) if engagement_values else None
        
        satisfaction_values = [c.overall_satisfaction for c in collaborations if c.overall_satisfaction is not None]
        avg_satisfaction = sum(satisfaction_values) / len(satisfaction_values) if satisfaction_values else None
        
        platforms = list(set(c.platform for c in collaborations))
        
        # Find best performing platform
        platform_roi = defaultdict(list)
        for c in collaborations:
            if c.roi is not None:
                platform_roi[c.platform].append(c.roi)
        
        best_platform = None
        if platform_roi:
            platform_avg_roi = {p: sum(rois) / len(rois) for p, rois in platform_roi.items()}
            best_platform = max(platform_avg_roi.items(), key=lambda x: x[1])[0]
        
        performance = KOLPerformanceMetrics(
            kol_id=kol.id,
            kol_name=kol.name,
            total_collaborations=len(collaborations),
            total_investment=total_investment,
            total_revenue=total_revenue if total_revenue > 0 else None,
            average_roi=avg_roi,
            average_engagement_rate=avg_engagement,
            average_satisfaction=avg_satisfaction,
            platforms=platforms,
            best_performing_platform=best_platform,
        )
        
        # Get top performing content
        top_contents = sorted(
            [
                {
                    "collaboration_id": c.id,
                    "platform": c.platform,
                    "engagement_rate": float(c.engagement_rate) if c.engagement_rate else 0,
                    "roi": float(c.roi) if c.roi else 0,
                    "published_at": c.published_at.isoformat(),
                }
                for c in collaborations
                if c.engagement_rate or c.roi
            ],
            key=lambda x: x["engagement_rate"],
            reverse=True
        )[:5]
        
        return KOLAnalytics(
            kol_id=kol.id,
            kol_name=kol.name,
            performance=performance,
            trend_data=[],
            top_contents=top_contents,
        )

    @staticmethod
    async def get_project_analytics(
        db: AsyncSession, project_id: int
    ) -> ProjectAnalytics:
        """Get comprehensive analytics for a project."""
        project = await db.get(Project, project_id)
        if not project:
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project {project_id} not found"
            )
        
        # Get all collaborations for this project
        collab_query = select(Collaboration).where(Collaboration.project_id == project_id)
        collab_result = await db.execute(collab_query)
        collaborations = collab_result.scalars().all()
        
        total_spent = sum(c.final_price for c in collaborations)
        total_revenue = sum(c.revenue for c in collaborations if c.revenue)
        
        overall_roi = None
        if total_spent > 0 and total_revenue > 0:
            overall_roi = Decimal((total_revenue - total_spent) / total_spent * 100).quantize(Decimal('0.01'))
        
        engagement_values = [c.engagement_rate for c in collaborations if c.engagement_rate is not None]
        avg_engagement = sum(engagement_values) / len(engagement_values) if engagement_values else None
        
        # Get task completion rate
        task_query = select(Task).where(Task.project_id == project_id)
        task_result = await db.execute(task_query)
        tasks = task_result.scalars().all()
        
        completed_tasks = sum(1 for t in tasks if t.status == 'completed')
        completion_rate = Decimal((completed_tasks / len(tasks) * 100) if tasks else 0).quantize(Decimal('0.01'))
        
        total_budget = project.budget_max if project.budget_max else project.budget_min
        budget_utilization = Decimal((total_spent / total_budget * 100) if total_budget else 0).quantize(Decimal('0.01'))
        
        performance = ProjectPerformanceMetrics(
            project_id=project.id,
            project_name=project.name,
            total_budget=total_budget,
            total_spent=total_spent,
            budget_utilization=budget_utilization,
            total_collaborations=len(collaborations),
            total_revenue=total_revenue if total_revenue > 0 else None,
            overall_roi=overall_roi,
            average_engagement_rate=avg_engagement,
            completion_rate=completion_rate,
        )
        
        # Platform breakdown
        platform_data = defaultdict(lambda: {
            'collaborations': 0,
            'investment': 0,
            'revenue': Decimal(0),
            'engagement_rates': []
        })
        
        for c in collaborations:
            platform_data[c.platform]['collaborations'] += 1
            platform_data[c.platform]['investment'] += c.final_price
            if c.revenue:
                platform_data[c.platform]['revenue'] += c.revenue
            if c.engagement_rate:
                platform_data[c.platform]['engagement_rates'].append(c.engagement_rate)
        
        platform_breakdown = []
        for platform, data in platform_data.items():
            roi = None
            if data['investment'] > 0 and data['revenue'] > 0:
                roi = Decimal((data['revenue'] - data['investment']) / data['investment'] * 100).quantize(Decimal('0.01'))
            
            avg_engagement = None
            if data['engagement_rates']:
                avg_engagement = sum(data['engagement_rates']) / len(data['engagement_rates'])
            
            platform_breakdown.append(ProjectPlatformBreakdown(
                platform=platform,
                collaborations=data['collaborations'],
                investment=data['investment'],
                revenue=data['revenue'] if data['revenue'] > 0 else None,
                roi=roi,
                avg_engagement_rate=avg_engagement,
            ))
        
        # Top performing KOLs
        kol_performance = defaultdict(lambda: {'roi': [], 'engagement': []})
        for c in collaborations:
            if c.roi:
                kol_performance[c.kol_id]['roi'].append(c.roi)
            if c.engagement_rate:
                kol_performance[c.kol_id]['engagement'].append(c.engagement_rate)
        
        top_kols = []
        for kol_id, perf in kol_performance.items():
            kol = await db.get(KOL, kol_id)
            if kol:
                avg_roi = sum(perf['roi']) / len(perf['roi']) if perf['roi'] else 0
                avg_engagement = sum(perf['engagement']) / len(perf['engagement']) if perf['engagement'] else 0
                top_kols.append({
                    'kol_id': kol_id,
                    'kol_name': kol.name,
                    'avg_roi': float(avg_roi),
                    'avg_engagement': float(avg_engagement),
                })
        
        top_kols = sorted(top_kols, key=lambda x: x['avg_roi'], reverse=True)[:5]
        
        return ProjectAnalytics(
            project_id=project.id,
            project_name=project.name,
            performance=performance,
            platform_breakdown=platform_breakdown,
            top_kols=top_kols,
            timeline=[],
        )

    @staticmethod
    async def get_platform_comparison(
        db: AsyncSession, filters: Optional[AnalyticsFilter] = None
    ) -> PlatformComparison:
        """Compare performance across platforms."""
        query = select(Collaboration)
        
        if filters:
            conditions = []
            if filters.project_id:
                conditions.append(Collaboration.project_id == filters.project_id)
            if filters.kol_id:
                conditions.append(Collaboration.kol_id == filters.kol_id)
            if filters.start_date:
                conditions.append(Collaboration.published_at >= filters.start_date)
            if filters.end_date:
                conditions.append(Collaboration.published_at <= filters.end_date)
            
            if conditions:
                query = query.where(and_(*conditions))
        
        result = await db.execute(query)
        collaborations = result.scalars().all()
        
        platform_data = defaultdict(lambda: {
            'collaborations': 0,
            'investment': 0,
            'revenue': Decimal(0),
            'roi_values': [],
            'engagement_rates': [],
            'views': 0,
        })
        
        for c in collaborations:
            platform_data[c.platform]['collaborations'] += 1
            platform_data[c.platform]['investment'] += c.final_price
            if c.revenue:
                platform_data[c.platform]['revenue'] += c.revenue
            if c.roi is not None:
                platform_data[c.platform]['roi_values'].append(c.roi)
            if c.engagement_rate is not None:
                platform_data[c.platform]['engagement_rates'].append(c.engagement_rate)
            if c.views:
                platform_data[c.platform]['views'] += c.views
        
        platforms = []
        for platform, data in platform_data.items():
            avg_roi = sum(data['roi_values']) / len(data['roi_values']) if data['roi_values'] else None
            avg_engagement = sum(data['engagement_rates']) / len(data['engagement_rates']) if data['engagement_rates'] else None
            
            avg_cpm = None
            if data['views'] > 0:
                avg_cpm = Decimal(data['investment'] / (data['views'] / 1000)).quantize(Decimal('0.01'))
            
            platforms.append(PlatformMetrics(
                platform=platform,
                total_collaborations=data['collaborations'],
                total_investment=data['investment'],
                total_revenue=data['revenue'] if data['revenue'] > 0 else None,
                average_roi=avg_roi,
                average_engagement_rate=avg_engagement,
                average_cpm=avg_cpm,
                total_reach=data['views'],
            ))
        
        # Determine best platforms
        best_roi_platform = None
        best_engagement_platform = None
        most_used_platform = None
        
        if platforms:
            platforms_with_roi = [p for p in platforms if p.average_roi is not None]
            if platforms_with_roi:
                best_roi_platform = max(platforms_with_roi, key=lambda p: p.average_roi).platform
            
            platforms_with_engagement = [p for p in platforms if p.average_engagement_rate is not None]
            if platforms_with_engagement:
                best_engagement_platform = max(platforms_with_engagement, key=lambda p: p.average_engagement_rate).platform
            
            most_used_platform = max(platforms, key=lambda p: p.total_collaborations).platform
        
        return PlatformComparison(
            platforms=platforms,
            best_roi_platform=best_roi_platform,
            best_engagement_platform=best_engagement_platform,
            most_used_platform=most_used_platform,
        )

    @staticmethod
    async def get_dashboard_overview(db: AsyncSession) -> DashboardOverview:
        """Get high-level dashboard overview."""
        # Count projects
        total_projects_query = select(func.count(Project.id))
        total_projects = await db.scalar(total_projects_query) or 0
        
        active_projects_query = select(func.count(Project.id)).where(Project.status == 'active')
        active_projects = await db.scalar(active_projects_query) or 0
        
        # Count KOLs
        total_kols_query = select(func.count(KOL.id))
        total_kols = await db.scalar(total_kols_query) or 0
        
        # Count collaborations
        total_collabs_query = select(func.count(Collaboration.id))
        total_collabs = await db.scalar(total_collabs_query) or 0
        
        # Get all collaborations for financial metrics
        collab_query = select(Collaboration)
        collab_result = await db.execute(collab_query)
        collaborations = collab_result.scalars().all()
        
        total_investment = sum(c.final_price for c in collaborations)
        total_revenue = sum(c.revenue for c in collaborations if c.revenue)
        
        overall_roi = None
        if total_investment > 0 and total_revenue > 0:
            overall_roi = Decimal((total_revenue - total_investment) / total_investment * 100).quantize(Decimal('0.01'))
        
        engagement_values = [c.engagement_rate for c in collaborations if c.engagement_rate is not None]
        avg_engagement = sum(engagement_values) / len(engagement_values) if engagement_values else None
        
        total_reach = sum(c.views for c in collaborations if c.views)
        
        # Platform distribution
        platform_distribution = {}
        for c in collaborations:
            platform_distribution[c.platform] = platform_distribution.get(c.platform, 0) + 1
        
        # Recent activity (last 30 days)
        thirty_days_ago = datetime.now().date() - timedelta(days=30)
        recent_collabs = sum(1 for c in collaborations if c.published_at >= thirty_days_ago)
        
        recent_tasks_query = select(func.count(Task.id)).where(
            and_(
                Task.status == 'completed',
                Task.updated_at >= thirty_days_ago
            )
        )
        recent_tasks = await db.scalar(recent_tasks_query) or 0
        
        return DashboardOverview(
            total_projects=total_projects,
            active_projects=active_projects,
            total_kols=total_kols,
            total_collaborations=total_collabs,
            total_investment=total_investment,
            total_revenue=total_revenue if total_revenue > 0 else None,
            overall_roi=overall_roi,
            avg_engagement_rate=avg_engagement,
            total_reach=total_reach,
            platform_distribution=platform_distribution,
            recent_collaborations=recent_collabs,
            recent_tasks_completed=recent_tasks,
        )
