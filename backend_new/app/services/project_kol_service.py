"""Service layer for ProjectKOLList operations."""
from typing import Optional, List, Tuple
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from datetime import datetime

from app.models.project_kol_list import ProjectKOLList, KOLStatus, KOLSource, AIRecommendation
from app.models.project import Project
from app.models.kol import KOL
from app.schemas.project_kol_list import (
    ProjectKOLCreate,
    ProjectKOLUpdate,
    ProjectKOLListParams,
    ProjectKOLListResponse,
    BatchReviewRequest
)
from app.core.exceptions import NotFoundException, ValidationException


class ProjectKOLService:
    """Service for managing project-KOL associations."""

    @staticmethod
    async def add_kol_to_project(
        db: AsyncSession,
        project_id: int,
        data: ProjectKOLCreate,
        current_user_id: int
    ) -> ProjectKOLList:
        """Add a KOL to a project."""
        # Verify project exists
        project_query = select(Project).where(Project.id == project_id)
        project_result = await db.execute(project_query)
        project = project_result.scalar_one_or_none()
        if not project:
            raise NotFoundException(f"Project with id {project_id} not found")

        # Verify KOL exists
        kol_query = select(KOL).where(KOL.id == data.kol_id)
        kol_result = await db.execute(kol_query)
        kol = kol_result.scalar_one_or_none()
        if not kol:
            raise NotFoundException(f"KOL with id {data.kol_id} not found")

        # Check if KOL already exists in project
        existing_query = select(ProjectKOLList).where(
            and_(
                ProjectKOLList.project_id == project_id,
                ProjectKOLList.kol_id == data.kol_id
            )
        )
        existing_result = await db.execute(existing_query)
        if existing_result.scalar_one_or_none():
            raise ValidationException(f"KOL {data.kol_id} already exists in project {project_id}")

        # Create association
        project_kol = ProjectKOLList(
            project_id=project_id,
            kol_id=data.kol_id,
            platform_account_id=data.platform_account_id,
            source=data.source,
            supplier_id=data.supplier_id,
            ai_score=data.ai_score,
            ai_recommendation=data.ai_recommendation,
            ai_reasoning=data.ai_reasoning,
            status=KOLStatus.PENDING
        )
        db.add(project_kol)
        await db.commit()
        await db.refresh(project_kol)
        return project_kol

    @staticmethod
    async def get_project_kol(
        db: AsyncSession,
        project_id: int,
        project_kol_id: int
    ) -> ProjectKOLList:
        """Get a specific project-KOL association."""
        query = select(ProjectKOLList).where(
            and_(
                ProjectKOLList.id == project_kol_id,
                ProjectKOLList.project_id == project_id
            )
        ).options(
            selectinload(ProjectKOLList.kol),
            selectinload(ProjectKOLList.platform_account)
        )
        result = await db.execute(query)
        project_kol = result.scalar_one_or_none()
        if not project_kol:
            raise NotFoundException(f"ProjectKOL with id {project_kol_id} not found in project {project_id}")
        return project_kol

    @staticmethod
    async def list_project_kols(
        db: AsyncSession,
        project_id: int,
        params: ProjectKOLListParams
    ) -> ProjectKOLListResponse:
        """List KOLs in a project with filtering and pagination."""
        # Verify project exists
        project_query = select(Project).where(Project.id == project_id)
        project_result = await db.execute(project_query)
        if not project_result.scalar_one_or_none():
            raise NotFoundException(f"Project with id {project_id} not found")

        # Build base query
        query = select(ProjectKOLList).where(
            ProjectKOLList.project_id == project_id
        )

        # Apply filters
        if params.status:
            query = query.where(ProjectKOLList.status == params.status)
        if params.source:
            query = query.where(ProjectKOLList.source == params.source)
        if params.ai_recommendation:
            query = query.where(ProjectKOLList.ai_recommendation == params.ai_recommendation)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # Apply sorting
        sort_column = getattr(ProjectKOLList, params.sort_by, ProjectKOLList.submitted_at)
        if params.sort_order == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())

        # Apply pagination
        query = query.offset((params.page - 1) * params.page_size).limit(params.page_size)
        query = query.options(
            selectinload(ProjectKOLList.kol),
            selectinload(ProjectKOLList.platform_account)
        )

        result = await db.execute(query)
        items = result.scalars().all()

        return ProjectKOLListResponse(
            items=items,
            total=total,
            page=params.page,
            page_size=params.page_size,
            total_pages=(total + params.page_size - 1) // params.page_size
        )

    @staticmethod
    async def update_project_kol(
        db: AsyncSession,
        project_id: int,
        project_kol_id: int,
        data: ProjectKOLUpdate,
        current_user_id: int
    ) -> ProjectKOLList:
        """Update a project-KOL association (review/status change)."""
        project_kol = await ProjectKOLService.get_project_kol(db, project_id, project_kol_id)

        # Update fields
        if data.status is not None:
            project_kol.status = data.status
            project_kol.decision_maker = current_user_id
            project_kol.reviewed_at = datetime.utcnow()
        if data.rejected_reason is not None:
            project_kol.rejected_reason = data.rejected_reason
        if data.internal_notes is not None:
            project_kol.internal_notes = data.internal_notes
        if data.platform_account_id is not None:
            project_kol.platform_account_id = data.platform_account_id

        await db.commit()
        await db.refresh(project_kol)
        return project_kol

    @staticmethod
    async def batch_review_kols(
        db: AsyncSession,
        project_id: int,
        data: BatchReviewRequest,
        current_user_id: int
    ) -> List[ProjectKOLList]:
        """Batch review multiple KOLs."""
        # Verify all KOLs exist and belong to project
        query = select(ProjectKOLList).where(
            and_(
                ProjectKOLList.id.in_(data.kol_ids),
                ProjectKOLList.project_id == project_id
            )
        )
        result = await db.execute(query)
        project_kols = result.scalars().all()

        if len(project_kols) != len(data.kol_ids):
            raise NotFoundException("Some KOLs not found in project")

        # Update all
        updated = []
        for project_kol in project_kols:
            project_kol.status = data.status
            project_kol.decision_maker = current_user_id
            project_kol.reviewed_at = datetime.utcnow()
            if data.rejected_reason:
                project_kol.rejected_reason = data.rejected_reason
            if data.internal_notes:
                project_kol.internal_notes = data.internal_notes
            updated.append(project_kol)

        await db.commit()
        for kol in updated:
            await db.refresh(kol)
        return updated

    @staticmethod
    async def remove_kol_from_project(
        db: AsyncSession,
        project_id: int,
        project_kol_id: int
    ) -> None:
        """Remove a KOL from project."""
        project_kol = await ProjectKOLService.get_project_kol(db, project_id, project_kol_id)
        await db.delete(project_kol)
        await db.commit()
