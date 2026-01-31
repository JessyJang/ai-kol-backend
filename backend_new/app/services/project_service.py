"""Project service for business logic."""
from typing import List, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload

from app.models.project import Project, ProjectStatus, ProjectType
from app.models.project_kol_list import ProjectKOLList, KOLStatus
# from app.models.task import Task, TaskStatus  # TODO: Will be added when Tasks module is implemented
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectListParams,
    ProjectStats,
)
from app.core.exceptions import NotFoundException, ValidationException


class ProjectService:
    """Service class for project operations."""

    @staticmethod
    async def create_project(
        db: AsyncSession, project_data: ProjectCreate, user_id: int
    ) -> Project:
        """Create a new project."""
        # Validate budget range
        if project_data.budget_min and project_data.budget_max:
            if project_data.budget_max < project_data.budget_min:
                raise ValidationException(
                    "budget_max must be greater than or equal to budget_min"
                )

        # Validate date range
        if project_data.start_date and project_data.deadline:
            if project_data.deadline < project_data.start_date:
                raise ValidationException(
                    "deadline must be after start_date"
                )

        project = Project(
            name=project_data.name,
            type=project_data.type,
            platforms=project_data.platforms,
            budget_min=project_data.budget_min,
            budget_max=project_data.budget_max,
            target_audience=project_data.target_audience,
            content_requirements=project_data.content_requirements,
            start_date=project_data.start_date,
            deadline=project_data.deadline,
            success_criteria=project_data.success_criteria,
            status=project_data.status or ProjectStatus.DRAFT,
            created_by=user_id,
        )

        db.add(project)
        await db.commit()
        await db.refresh(project)
        return project

    @staticmethod
    async def get_project(db: AsyncSession, project_id: int) -> Project:
        """Get project by ID."""
        result = await db.execute(
            select(Project).where(Project.id == project_id)
        )
        project = result.scalar_one_or_none()

        if not project:
            raise NotFoundException(f"Project with id {project_id} not found")

        return project

    @staticmethod
    async def get_project_list(
        db: AsyncSession, params: ProjectListParams
    ) -> Tuple[List[Project], int]:
        """Get paginated and filtered project list."""
        query = select(Project)

        # Apply filters
        if params.status:
            query = query.where(Project.status == params.status)

        if params.type:
            query = query.where(Project.type == params.type)

        if params.platform:
            # Filter projects that include this platform in their platforms list
            query = query.where(
                func.json_contains(Project.platforms, f'"{params.platform}"')
            )

        if params.search:
            search_term = f"%{params.search}%"
            query = query.where(
                or_(
                    Project.name.ilike(search_term),
                    Project.content_requirements.ilike(search_term),
                )
            )

        if params.created_by:
            query = query.where(Project.created_by == params.created_by)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)

        # Apply sorting
        if params.sort_order.lower() == "asc":
            query = query.order_by(getattr(Project, params.sort_by).asc())
        else:
            query = query.order_by(getattr(Project, params.sort_by).desc())

        # Apply pagination
        query = query.offset((params.page - 1) * params.page_size).limit(
            params.page_size
        )

        result = await db.execute(query)
        projects = list(result.scalars().all())

        return projects, total

    @staticmethod
    async def update_project(
        db: AsyncSession, project_id: int, project_data: ProjectUpdate
    ) -> Project:
        """Update project."""
        project = await ProjectService.get_project(db, project_id)

        # Update fields if provided
        update_data = project_data.model_dump(exclude_unset=True)

        # Validate budget if both provided
        if "budget_min" in update_data or "budget_max" in update_data:
            min_budget = update_data.get("budget_min", project.budget_min)
            max_budget = update_data.get("budget_max", project.budget_max)
            if min_budget and max_budget and max_budget < min_budget:
                raise ValidationException(
                    "budget_max must be greater than or equal to budget_min"
                )

        # Validate dates if both provided
        if "start_date" in update_data or "deadline" in update_data:
            start = update_data.get("start_date", project.start_date)
            end = update_data.get("deadline", project.deadline)
            if start and end and end < start:
                raise ValidationException("deadline must be after start_date")

        for key, value in update_data.items():
            setattr(project, key, value)

        await db.commit()
        await db.refresh(project)
        return project

    @staticmethod
    async def delete_project(db: AsyncSession, project_id: int) -> None:
        """Delete project."""
        project = await ProjectService.get_project(db, project_id)
        await db.delete(project)
        await db.commit()

    @staticmethod
    async def update_project_status(
        db: AsyncSession, project_id: int, status: ProjectStatus
    ) -> Project:
        """Update project status."""
        project = await ProjectService.get_project(db, project_id)
        project.status = status
        await db.commit()
        await db.refresh(project)
        return project

    @staticmethod
    async def get_project_stats(db: AsyncSession, project_id: int) -> ProjectStats:
        """Get project statistics."""
        # Verify project exists
        await ProjectService.get_project(db, project_id)

        # Get KOL statistics
        kol_count_query = select(func.count()).where(
            ProjectKOLList.project_id == project_id
        )
        total_kols = await db.scalar(kol_count_query) or 0

        kol_status_query = select(
            ProjectKOLList.status, func.count(ProjectKOLList.id)
        ).where(ProjectKOLList.project_id == project_id).group_by(
            ProjectKOLList.status
        )
        kol_status_result = await db.execute(kol_status_query)
        kols_by_status = {status.value: count for status, count in kol_status_result}

        # Get task statistics
        # TODO: Uncomment when Tasks module is implemented
        # task_count_query = select(func.count()).where(
        #     Task.project_id == project_id
        # )
        # total_tasks = await db.scalar(task_count_query) or 0
        #
        # task_status_query = select(
        #     Task.status, func.count(Task.id)
        # ).where(Task.project_id == project_id).group_by(Task.status)
        # task_status_result = await db.execute(task_status_query)
        # tasks_by_status = {str(status): count for status, count in task_status_result}
        #
        # completed_tasks = tasks_by_status.get(str(TaskStatus.COMPLETED), 0)
        total_tasks = 0
        tasks_by_status = {}
        completed_tasks = 0

        # Get budget statistics
        # TODO: Implement when Quote module is ready
        # Budget data comes from Quote table, not ProjectKOLList
        # spent_query = select(func.sum(Quote.amount)).join(
        #     ProjectKOLList, Quote.project_kol_id == ProjectKOLList.id
        # ).where(
        #     and_(
        #         ProjectKOLList.project_id == project_id,
        #         ProjectKOLList.status.in_([KOLStatus.COLLABORATING, KOLStatus.COMPLETED]),
        #         Quote.status == QuoteStatus.ACCEPTED
        #     )
        # )
        # total_spent = await db.scalar(spent_query) or 0
        # estimated_query = select(func.sum(Quote.amount)).join(
        #     ProjectKOLList, Quote.project_kol_id == ProjectKOLList.id
        # ).where(ProjectKOLList.project_id == project_id)
        # estimated_total = await db.scalar(estimated_query) or 0
        total_spent = 0
        estimated_total = 0

        # Get performance statistics (placeholder - would need actual data from content/collaborations)
        total_exposure = 0
        total_engagement = 0

        return ProjectStats(
            total_kols=total_kols,
            kols_by_status=kols_by_status,
            total_tasks=total_tasks,
            tasks_by_status=tasks_by_status,
            completed_tasks=completed_tasks,
            total_spent=total_spent,
            estimated_total=estimated_total,
            total_exposure=total_exposure,
            total_engagement=total_engagement,
        )

    @staticmethod
    async def get_projects_by_status(
        db: AsyncSession, status: ProjectStatus
    ) -> List[Project]:
        """Get all projects with a specific status."""
        result = await db.execute(select(Project).where(Project.status == status))
        return list(result.scalars().all())

    @staticmethod
    async def get_user_projects(
        db: AsyncSession, user_id: int
    ) -> List[Project]:
        """Get all projects created by a user."""
        result = await db.execute(
            select(Project).where(Project.created_by == user_id)
        )
        return list(result.scalars().all())
