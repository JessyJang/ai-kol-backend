"""Service layer for Content operations."""
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.content import Content, ContentStatus, ContentType
from app.models.project import Project
from app.models.project_kol_list import ProjectKOLList
from app.models.kol import KOL
from app.schemas.content import (
    ContentCreate,
    ContentUpdate,
    ContentStatusUpdate,
    ContentMetricsUpdate,
    ContentFilter,
    ContentStatistics,
)
from app.core.exceptions import NotFoundException, ValidationException


class ContentService:
    """Service for managing content."""

    @staticmethod
    async def create_content(
        db: AsyncSession, content_data: ContentCreate, creator_id: int
    ) -> Content:
        """Create a new content."""
        # Verify project exists
        project_result = await db.execute(
            select(Project).where(Project.id == content_data.project_id)
        )
        project = project_result.scalar_one_or_none()
        if not project:
            raise NotFoundException(f"Project with id {content_data.project_id} not found")

        # Verify project_kol exists and belongs to project
        project_kol_result = await db.execute(
            select(ProjectKOLList).where(
                and_(
                    ProjectKOLList.id == content_data.project_kol_id,
                    ProjectKOLList.project_id == content_data.project_id,
                )
            )
        )
        project_kol = project_kol_result.scalar_one_or_none()
        if not project_kol:
            raise NotFoundException(
                f"ProjectKOL with id {content_data.project_kol_id} not found or doesn't belong to project"
            )

        # Verify KOL exists
        kol_result = await db.execute(select(KOL).where(KOL.id == content_data.kol_id))
        kol = kol_result.scalar_one_or_none()
        if not kol:
            raise NotFoundException(f"KOL with id {content_data.kol_id} not found")

        # Verify platform is in project's platforms
        if content_data.platform not in project.platforms:
            raise ValidationException(
                f"Platform {content_data.platform} not in project's platforms: {project.platforms}"
            )

        # Create content
        content = Content(
            **content_data.model_dump(exclude={"status"}),
            status=content_data.status or ContentStatus.DRAFT,
            created_by=creator_id,
        )

        db.add(content)
        await db.commit()
        await db.refresh(content)
        return content

    @staticmethod
    async def get_content(db: AsyncSession, content_id: int) -> Content:
        """Get content by ID."""
        result = await db.execute(
            select(Content)
            .options(
                selectinload(Content.project),
                selectinload(Content.project_kol),
                selectinload(Content.kol),
            )
            .where(Content.id == content_id)
        )
        content = result.scalar_one_or_none()
        if not content:
            raise NotFoundException(f"Content with id {content_id} not found")
        return content

    @staticmethod
    async def list_contents(
        db: AsyncSession,
        filters: Optional[ContentFilter] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Content], int]:
        """List contents with filtering and pagination."""
        query = select(Content).options(
            selectinload(Content.project),
            selectinload(Content.kol),
        )

        # Apply filters
        if filters:
            conditions = []
            if filters.project_id is not None:
                conditions.append(Content.project_id == filters.project_id)
            if filters.project_kol_id is not None:
                conditions.append(Content.project_kol_id == filters.project_kol_id)
            if filters.kol_id is not None:
                conditions.append(Content.kol_id == filters.kol_id)
            if filters.content_type is not None:
                conditions.append(Content.content_type == filters.content_type)
            if filters.platform is not None:
                conditions.append(Content.platform == filters.platform)
            if filters.status is not None:
                conditions.append(Content.status == filters.status)
            if filters.published_after is not None:
                conditions.append(Content.actual_publish_date >= filters.published_after)
            if filters.published_before is not None:
                conditions.append(Content.actual_publish_date <= filters.published_before)
            if filters.has_metrics is not None:
                if filters.has_metrics:
                    conditions.append(Content.metrics.isnot(None))
                else:
                    conditions.append(Content.metrics.is_(None))

            if conditions:
                query = query.where(and_(*conditions))

        # Get total count
        count_query = select(func.count()).select_from(Content)
        if filters:
            count_query = count_query.where(and_(*conditions)) if conditions else count_query
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        # Apply pagination
        query = query.order_by(Content.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)

        result = await db.execute(query)
        contents = result.scalars().all()

        return list(contents), total

    @staticmethod
    async def update_content(
        db: AsyncSession, content_id: int, content_data: ContentUpdate
    ) -> Content:
        """Update content."""
        content = await ContentService.get_content(db, content_id)

        # Update fields
        update_data = content_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(content, field, value)

        # Update metrics timestamp if metrics changed
        if "metrics" in update_data:
            content.last_metrics_update = datetime.now(timezone.utc)

        await db.commit()
        await db.refresh(content)
        return content

    @staticmethod
    async def update_content_status(
        db: AsyncSession,
        content_id: int,
        status_data: ContentStatusUpdate,
        reviewer_id: Optional[int] = None,
    ) -> Content:
        """Update content status with proper state transitions."""
        content = await ContentService.get_content(db, content_id)

        old_status = content.status
        new_status = status_data.status

        # Validate state transitions
        valid_transitions = {
            ContentStatus.DRAFT: [ContentStatus.PENDING_REVIEW, ContentStatus.TAKEN_DOWN],
            ContentStatus.PENDING_REVIEW: [ContentStatus.APPROVED, ContentStatus.DRAFT],
            ContentStatus.APPROVED: [ContentStatus.PUBLISHED, ContentStatus.DRAFT],
            ContentStatus.PUBLISHED: [ContentStatus.TAKEN_DOWN],
            ContentStatus.TAKEN_DOWN: [ContentStatus.DRAFT],
        }

        if new_status not in valid_transitions.get(old_status, []):
            raise ValidationException(
                f"Invalid status transition from {old_status} to {new_status}"
            )

        # Update status
        content.status = new_status

        # Update relevant fields based on status
        if new_status == ContentStatus.APPROVED:
            content.review_date = datetime.now(timezone.utc)
            if reviewer_id:
                content.reviewed_by = reviewer_id

        if new_status == ContentStatus.PUBLISHED:
            if status_data.actual_publish_date:
                content.actual_publish_date = status_data.actual_publish_date
            elif not content.actual_publish_date:
                content.actual_publish_date = datetime.now(timezone.utc)

        # Add notes if provided
        if status_data.notes:
            current_notes = content.notes or ""
            timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            new_note = f"[{timestamp}] Status changed to {new_status}: {status_data.notes}"
            content.notes = f"{current_notes}\n{new_note}" if current_notes else new_note

        await db.commit()
        await db.refresh(content)
        return content

    @staticmethod
    async def update_content_metrics(
        db: AsyncSession, content_id: int, metrics_data: ContentMetricsUpdate
    ) -> Content:
        """Update content performance metrics."""
        content = await ContentService.get_content(db, content_id)

        # Replace metrics entirely with new data
        content.metrics = metrics_data.metrics
        content.last_metrics_update = datetime.now(timezone.utc)

        await db.commit()
        await db.refresh(content)
        return content

    @staticmethod
    async def delete_content(db: AsyncSession, content_id: int) -> None:
        """Delete content."""
        content = await ContentService.get_content(db, content_id)
        await db.delete(content)
        await db.commit()

    @staticmethod
    async def get_content_statistics(
        db: AsyncSession, filters: Optional[ContentFilter] = None
    ) -> ContentStatistics:
        """Get content statistics."""
        query = select(Content)

        # Apply filters
        conditions = []
        if filters:
            if filters.project_id is not None:
                conditions.append(Content.project_id == filters.project_id)
            if filters.kol_id is not None:
                conditions.append(Content.kol_id == filters.kol_id)
            if filters.platform is not None:
                conditions.append(Content.platform == filters.platform)

        if conditions:
            query = query.where(and_(*conditions))

        result = await db.execute(query)
        contents = result.scalars().all()

        # Calculate statistics
        total_contents = len(contents)
        by_status: Dict[str, int] = {}
        by_type: Dict[str, int] = {}
        by_platform: Dict[str, int] = {}
        total_views = 0
        total_engagement = 0
        engagement_rates = []

        for content in contents:
            # Count by status
            status_key = content.status.value
            by_status[status_key] = by_status.get(status_key, 0) + 1

            # Count by type
            type_key = content.content_type.value
            by_type[type_key] = by_type.get(type_key, 0) + 1

            # Count by platform
            platform_key = content.platform
            by_platform[platform_key] = by_platform.get(platform_key, 0) + 1

            # Aggregate metrics
            if content.metrics:
                total_views += content.metrics.get("views", 0)
                total_engagement += content.total_engagement
                if content.engagement_rate > 0:
                    engagement_rates.append(content.engagement_rate)

        average_engagement_rate = (
            sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0.0
        )

        return ContentStatistics(
            total_contents=total_contents,
            by_status=by_status,
            by_type=by_type,
            by_platform=by_platform,
            total_views=total_views,
            total_engagement=total_engagement,
            average_engagement_rate=round(average_engagement_rate, 2),
        )
