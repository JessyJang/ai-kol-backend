"""Task service for business logic."""
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.task import Task, TaskStatus
from app.models.project import Project
from app.models.project_kol_list import ProjectKOLList
from app.models.user import User
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskStatusUpdate,
    TaskListParams,
    TaskStatistics,
)
from app.core.exceptions import NotFoundException, ValidationException


class TaskService:
    """Service for task management."""

    @staticmethod
    async def create_task(
        db: AsyncSession, task_data: TaskCreate, creator_id: int
    ) -> Task:
        """Create a new task."""
        # Verify project exists
        project_result = await db.execute(
            select(Project).where(Project.id == task_data.project_id)
        )
        project = project_result.scalar_one_or_none()
        if not project:
            raise NotFoundException(f"Project with id {task_data.project_id} not found")

        # Verify project_kol_id if provided
        if task_data.project_kol_id:
            project_kol_result = await db.execute(
                select(ProjectKOLList).where(
                    and_(
                        ProjectKOLList.id == task_data.project_kol_id,
                        ProjectKOLList.project_id == task_data.project_id,
                    )
                )
            )
            project_kol = project_kol_result.scalar_one_or_none()
            if not project_kol:
                raise NotFoundException(
                    f"ProjectKOL with id {task_data.project_kol_id} not found in project {task_data.project_id}"
                )

        # Verify assignee if provided
        if task_data.assignee_id:
            assignee_result = await db.execute(
                select(User).where(User.id == task_data.assignee_id)
            )
            assignee = assignee_result.scalar_one_or_none()
            if not assignee:
                raise NotFoundException(f"User with id {task_data.assignee_id} not found")

        # Create task
        task = Task(
            project_id=task_data.project_id,
            project_kol_id=task_data.project_kol_id,
            title=task_data.title,
            description=task_data.description,
            task_type=task_data.task_type,
            priority=task_data.priority,
            assignee_id=task_data.assignee_id,
            creator_id=creator_id,
            due_date=task_data.due_date,
            notes=task_data.notes,
            status=TaskStatus.PENDING,
            progress=0,
        )

        db.add(task)
        await db.commit()
        await db.refresh(task)
        return task

    @staticmethod
    async def get_task(db: AsyncSession, task_id: int) -> Optional[Task]:
        """Get task by ID."""
        result = await db.execute(
            select(Task)
            .options(
                selectinload(Task.project),
                selectinload(Task.project_kol),
                selectinload(Task.assignee),
                selectinload(Task.creator),
            )
            .where(Task.id == task_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_tasks(
        db: AsyncSession, params: TaskListParams
    ) -> tuple[list[Task], int]:
        """List tasks with filtering and pagination."""
        # Build query
        query = select(Task).options(
            selectinload(Task.project),
            selectinload(Task.project_kol),
            selectinload(Task.assignee),
            selectinload(Task.creator),
        )

        # Apply filters
        filters = []
        if params.project_id:
            filters.append(Task.project_id == params.project_id)
        if params.project_kol_id:
            filters.append(Task.project_kol_id == params.project_kol_id)
        if params.task_type:
            filters.append(Task.task_type == params.task_type)
        if params.status:
            filters.append(Task.status == params.status)
        if params.priority:
            filters.append(Task.priority == params.priority)
        if params.assignee_id:
            filters.append(Task.assignee_id == params.assignee_id)
        if params.creator_id:
            filters.append(Task.creator_id == params.creator_id)
        if params.overdue_only:
            now = datetime.now(timezone.utc)
            filters.append(
                and_(
                    Task.due_date < now,
                    Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS]),
                )
            )

        if filters:
            query = query.where(and_(*filters))

        # Count total
        count_query = select(func.count()).select_from(Task)
        if filters:
            count_query = count_query.where(and_(*filters))
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        # Apply pagination
        query = query.order_by(Task.created_at.desc())
        query = query.offset((params.page - 1) * params.page_size).limit(params.page_size)

        # Execute query
        result = await db.execute(query)
        tasks = result.scalars().all()

        return list(tasks), total

    @staticmethod
    async def update_task(
        db: AsyncSession, task_id: int, task_data: TaskUpdate
    ) -> Task:
        """Update task."""
        task = await TaskService.get_task(db, task_id)
        if not task:
            raise NotFoundException(f"Task with id {task_id} not found")

        # Update fields
        update_data = task_data.model_dump(exclude_unset=True)

        # Verify assignee if being updated
        if "assignee_id" in update_data and update_data["assignee_id"]:
            assignee_result = await db.execute(
                select(User).where(User.id == update_data["assignee_id"])
            )
            assignee = assignee_result.scalar_one_or_none()
            if not assignee:
                raise NotFoundException(
                    f"User with id {update_data['assignee_id']} not found"
                )

        # Auto-set completed_at when status becomes completed
        if "status" in update_data and update_data["status"] == TaskStatus.COMPLETED:
            update_data["completed_at"] = datetime.now(timezone.utc)
            update_data["progress"] = 100

        for field, value in update_data.items():
            setattr(task, field, value)

        await db.commit()
        await db.refresh(task)
        return task

    @staticmethod
    async def update_task_status(
        db: AsyncSession, task_id: int, status_data: TaskStatusUpdate
    ) -> Task:
        """Update task status."""
        task = await TaskService.get_task(db, task_id)
        if not task:
            raise NotFoundException(f"Task with id {task_id} not found")

        task.status = status_data.status

        # Auto-update progress based on status
        if status_data.status == TaskStatus.COMPLETED:
            task.progress = 100
            task.completed_at = datetime.now(timezone.utc)
        elif status_data.status == TaskStatus.IN_PROGRESS and task.progress == 0:
            task.progress = 10

        # Append notes if provided
        if status_data.notes:
            timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
            new_note = f"[{timestamp}] Status changed to {status_data.status.value}: {status_data.notes}"
            if task.notes:
                task.notes = f"{task.notes}\n{new_note}"
            else:
                task.notes = new_note

        await db.commit()
        await db.refresh(task)
        return task

    @staticmethod
    async def delete_task(db: AsyncSession, task_id: int) -> None:
        """Delete task."""
        task = await TaskService.get_task(db, task_id)
        if not task:
            raise NotFoundException(f"Task with id {task_id} not found")

        await db.delete(task)
        await db.commit()

    @staticmethod
    async def get_task_statistics(
        db: AsyncSession, project_id: Optional[int] = None
    ) -> TaskStatistics:
        """Get task statistics."""
        # Build base query
        query = select(Task)
        if project_id:
            query = query.where(Task.project_id == project_id)

        result = await db.execute(query)
        tasks = result.scalars().all()

        # Calculate statistics
        total = len(tasks)
        pending = sum(1 for t in tasks if t.status == TaskStatus.PENDING)
        in_progress = sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS)
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        cancelled = sum(1 for t in tasks if t.status == TaskStatus.CANCELLED)

        # Count overdue tasks
        now = datetime.now(timezone.utc)
        overdue = sum(
            1
            for t in tasks
            if t.due_date
            and t.due_date < now
            and t.status in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]
        )

        # Group by type
        by_type = {}
        for task in tasks:
            type_key = task.task_type.value
            by_type[type_key] = by_type.get(type_key, 0) + 1

        # Group by priority
        by_priority = {}
        for task in tasks:
            priority_key = task.priority.value
            by_priority[priority_key] = by_priority.get(priority_key, 0) + 1

        return TaskStatistics(
            total_tasks=total,
            pending=pending,
            in_progress=in_progress,
            completed=completed,
            cancelled=cancelled,
            overdue=overdue,
            by_type=by_type,
            by_priority=by_priority,
        )
