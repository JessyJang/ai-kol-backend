"""Collaboration service layer."""
from datetime import datetime
from typing import Optional
from decimal import Decimal

from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models.collaboration import Collaboration
from app.schemas.collaboration import (
    CollaborationCreate,
    CollaborationUpdate,
    CollaborationMetricsUpdate,
    CollaborationReviewCreate,
    CollaborationFilter,
    CollaborationStatistics,
)


class CollaborationService:
    """Service for collaboration operations."""

    @staticmethod
    async def create_collaboration(
        db: AsyncSession, collaboration_data: CollaborationCreate
    ) -> Collaboration:
        """Create a new collaboration record."""
        # Verify project and KOL exist
        from app.models.project import Project
        from app.models.kol import KOL
        
        project = await db.get(Project, collaboration_data.project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project {collaboration_data.project_id} not found"
            )
        
        kol = await db.get(KOL, collaboration_data.kol_id)
        if not kol:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"KOL {collaboration_data.kol_id} not found"
            )
        
        # Verify supplier if provided
        if collaboration_data.supplier_id:
            from app.models.supplier import Supplier
            supplier = await db.get(Supplier, collaboration_data.supplier_id)
            if not supplier:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Supplier {collaboration_data.supplier_id} not found"
                )
        
        collaboration = Collaboration(**collaboration_data.model_dump())
        db.add(collaboration)
        await db.commit()
        await db.refresh(collaboration)
        return collaboration

    @staticmethod
    async def get_collaboration(db: AsyncSession, collaboration_id: int) -> Collaboration:
        """Get collaboration by ID."""
        collaboration = await db.get(Collaboration, collaboration_id)
        if not collaboration:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collaboration {collaboration_id} not found"
            )
        return collaboration

    @staticmethod
    async def list_collaborations(
        db: AsyncSession,
        filters: Optional[CollaborationFilter] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Collaboration], int]:
        """List collaborations with optional filters."""
        query = select(Collaboration)
        
        # Apply filters
        if filters:
            conditions = []
            
            if filters.project_id is not None:
                conditions.append(Collaboration.project_id == filters.project_id)
            
            if filters.kol_id is not None:
                conditions.append(Collaboration.kol_id == filters.kol_id)
            
            if filters.supplier_id is not None:
                conditions.append(Collaboration.supplier_id == filters.supplier_id)
            
            if filters.platform:
                conditions.append(Collaboration.platform == filters.platform)
            
            if filters.cooperation_type:
                conditions.append(Collaboration.cooperation_type == filters.cooperation_type)
            
            if filters.min_roi is not None:
                conditions.append(Collaboration.roi >= filters.min_roi)
            
            if filters.max_roi is not None:
                conditions.append(Collaboration.roi <= filters.max_roi)
            
            if filters.min_rating is not None:
                conditions.append(Collaboration.overall_satisfaction >= filters.min_rating)
            
            if filters.published_after:
                conditions.append(Collaboration.published_at >= filters.published_after)
            
            if filters.published_before:
                conditions.append(Collaboration.published_at <= filters.published_before)
            
            if conditions:
                query = query.where(and_(*conditions))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)
        
        # Apply pagination and sorting
        query = query.order_by(desc(Collaboration.published_at))
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        collaborations = result.scalars().all()
        
        return list(collaborations), total or 0

    @staticmethod
    async def update_collaboration(
        db: AsyncSession, collaboration_id: int, update_data: CollaborationUpdate
    ) -> Collaboration:
        """Update collaboration basic information."""
        collaboration = await CollaborationService.get_collaboration(db, collaboration_id)
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(collaboration, key, value)
        
        await db.commit()
        await db.refresh(collaboration)
        return collaboration

    @staticmethod
    async def update_metrics(
        db: AsyncSession, collaboration_id: int, metrics_data: CollaborationMetricsUpdate
    ) -> Collaboration:
        """Update collaboration performance metrics and calculate derived values."""
        collaboration = await CollaborationService.get_collaboration(db, collaboration_id)
        
        # Update metrics
        update_dict = metrics_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(collaboration, key, value)
        
        # Calculate engagement rate if we have views and engagement metrics
        if collaboration.views and collaboration.views > 0:
            total_engagement = (
                (collaboration.likes or 0) +
                (collaboration.comments or 0) +
                (collaboration.shares or 0)
            )
            collaboration.engagement_rate = Decimal(
                (total_engagement / collaboration.views * 100)
            ).quantize(Decimal('0.01'))
        
        # Calculate ROI if we have revenue
        if collaboration.revenue is not None and collaboration.final_price > 0:
            roi = ((collaboration.revenue - collaboration.final_price) / collaboration.final_price * 100)
            collaboration.roi = Decimal(roi).quantize(Decimal('0.01'))
        
        await db.commit()
        await db.refresh(collaboration)
        return collaboration

    @staticmethod
    async def create_review(
        db: AsyncSession, collaboration_id: int, review_data: CollaborationReviewCreate
    ) -> Collaboration:
        """Create or update collaboration review."""
        collaboration = await CollaborationService.get_collaboration(db, collaboration_id)
        
        # Update review fields
        collaboration.content_quality_rating = review_data.content_quality_rating
        collaboration.execution_rating = review_data.execution_rating
        collaboration.audience_feedback_rating = review_data.audience_feedback_rating
        collaboration.overall_satisfaction = review_data.overall_satisfaction
        collaboration.review_text = review_data.review_text
        
        await db.commit()
        await db.refresh(collaboration)
        return collaboration

    @staticmethod
    async def delete_collaboration(db: AsyncSession, collaboration_id: int) -> None:
        """Delete a collaboration record."""
        collaboration = await CollaborationService.get_collaboration(db, collaboration_id)
        await db.delete(collaboration)
        await db.commit()

    @staticmethod
    async def get_statistics(
        db: AsyncSession, filters: Optional[CollaborationFilter] = None
    ) -> CollaborationStatistics:
        """Get collaboration statistics with optional filters."""
        query = select(Collaboration)
        
        # Apply same filters as list_collaborations
        if filters:
            conditions = []
            
            if filters.project_id is not None:
                conditions.append(Collaboration.project_id == filters.project_id)
            
            if filters.kol_id is not None:
                conditions.append(Collaboration.kol_id == filters.kol_id)
            
            if filters.supplier_id is not None:
                conditions.append(Collaboration.supplier_id == filters.supplier_id)
            
            if filters.platform:
                conditions.append(Collaboration.platform == filters.platform)
            
            if filters.cooperation_type:
                conditions.append(Collaboration.cooperation_type == filters.cooperation_type)
            
            if filters.published_after:
                conditions.append(Collaboration.published_at >= filters.published_after)
            
            if filters.published_before:
                conditions.append(Collaboration.published_at <= filters.published_before)
            
            if conditions:
                query = query.where(and_(*conditions))
        
        result = await db.execute(query)
        collaborations = result.scalars().all()
        
        if not collaborations:
            return CollaborationStatistics(
                total_collaborations=0,
                total_investment=0,
                by_platform={},
                top_kols_by_roi=[],
                top_kols_by_engagement=[],
            )
        
        # Calculate statistics
        total_investment = sum(c.final_price for c in collaborations)
        total_revenue = sum(c.revenue for c in collaborations if c.revenue is not None)
        
        # Calculate averages
        roi_values = [c.roi for c in collaborations if c.roi is not None]
        avg_roi = sum(roi_values) / len(roi_values) if roi_values else None
        
        engagement_values = [c.engagement_rate for c in collaborations if c.engagement_rate is not None]
        avg_engagement = sum(engagement_values) / len(engagement_values) if engagement_values else None
        
        satisfaction_values = [c.overall_satisfaction for c in collaborations if c.overall_satisfaction is not None]
        avg_satisfaction = sum(satisfaction_values) / len(satisfaction_values) if satisfaction_values else None
        
        # Platform breakdown
        by_platform = {}
        for collab in collaborations:
            platform = collab.platform
            by_platform[platform] = by_platform.get(platform, 0) + 1
        
        # Top KOLs by ROI
        kols_with_roi = [c for c in collaborations if c.roi is not None]
        top_by_roi = sorted(kols_with_roi, key=lambda x: x.roi, reverse=True)[:5]
        top_kols_roi = [
            {"kol_id": c.kol_id, "roi": float(c.roi), "project_id": c.project_id}
            for c in top_by_roi
        ]
        
        # Top KOLs by engagement
        kols_with_engagement = [c for c in collaborations if c.engagement_rate is not None]
        top_by_engagement = sorted(kols_with_engagement, key=lambda x: x.engagement_rate, reverse=True)[:5]
        top_kols_engagement = [
            {"kol_id": c.kol_id, "engagement_rate": float(c.engagement_rate), "project_id": c.project_id}
            for c in top_by_engagement
        ]
        
        return CollaborationStatistics(
            total_collaborations=len(collaborations),
            total_investment=total_investment,
            total_revenue=total_revenue if total_revenue > 0 else None,
            average_roi=avg_roi,
            average_engagement_rate=avg_engagement,
            average_overall_satisfaction=avg_satisfaction,
            by_platform=by_platform,
            top_kols_by_roi=top_kols_roi,
            top_kols_by_engagement=top_kols_engagement,
        )
