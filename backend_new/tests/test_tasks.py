"""Tests for Task API endpoints."""
import pytest
from datetime import datetime, timedelta, timezone
from httpx import AsyncClient

from app.models.task import TaskType, TaskStatus, TaskPriority


class TestTaskAPI:
    """Test cases for Task API."""

    @pytest.mark.asyncio
    async def test_create_task_success(self, async_client: AsyncClient, test_project, test_user):
        """Test creating a task successfully."""
        task_data = {
            "project_id": test_project.id,
            "title": "Screen KOLs for campaign",
            "description": "Review and select suitable KOLs",
            "task_type": TaskType.KOL_SCREENING.value,
            "priority": TaskPriority.HIGH.value,
            "due_date": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        }

        response = await async_client.post("/api/v1/tasks", json=task_data)

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["project_id"] == test_project.id
        assert data["task_type"] == TaskType.KOL_SCREENING.value
        assert data["status"] == TaskStatus.PENDING.value
        assert data["progress"] == 0
        assert "id" in data

    @pytest.mark.asyncio
    async def test_create_task_with_assignee(self, async_client: AsyncClient, test_project, test_user):
        """Test creating a task with assignee."""
        task_data = {
            "project_id": test_project.id,
            "title": "Review content",
            "task_type": TaskType.CONTENT_REVIEW.value,
            "priority": TaskPriority.MEDIUM.value,
            "assignee_id": test_user.id,
        }

        response = await async_client.post("/api/v1/tasks", json=task_data)

        assert response.status_code == 201
        data = response.json()
        assert data["assignee_id"] == test_user.id

    @pytest.mark.asyncio
    async def test_create_task_invalid_project(self, async_client: AsyncClient):
        """Test creating task with non-existent project."""
        task_data = {
            "project_id": 99999,
            "title": "Invalid task",
            "task_type": TaskType.KOL_SCREENING.value,
            "priority": TaskPriority.LOW.value,
        }

        response = await async_client.post("/api/v1/tasks", json=task_data)

        assert response.status_code == 404
        assert "not found" in response.json()["message"].lower()

    @pytest.mark.asyncio
    async def test_list_tasks_all(self, async_client: AsyncClient, test_project):
        """Test listing all tasks."""
        # Create multiple tasks
        tasks_data = [
            {
                "project_id": test_project.id,
                "title": f"Task {i}",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.MEDIUM.value,
            }
            for i in range(3)
        ]

        for task_data in tasks_data:
            await async_client.post("/api/v1/tasks", json=task_data)

        response = await async_client.get("/api/v1/tasks")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 3
        assert len(data["items"]) >= 3
        assert data["page"] == 1

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_project(
        self, async_client: AsyncClient, test_project, test_user
    ):
        """Test filtering tasks by project."""
        # Create tasks for specific project
        for i in range(2):
            await async_client.post(
                "/api/v1/tasks",
                json={
                    "project_id": test_project.id,
                    "title": f"Project task {i}",
                    "task_type": TaskType.KOL_SCREENING.value,
                    "priority": TaskPriority.LOW.value,
                },
            )

        response = await async_client.get(f"/api/v1/tasks?project_id={test_project.id}")

        assert response.status_code == 200
        data = response.json()
        assert all(item["project_id"] == test_project.id for item in data["items"])

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_status(
        self, async_client: AsyncClient, test_project
    ):
        """Test filtering tasks by status."""
        # Create task
        create_response = await async_client.post(
            "/api/v1/tasks",
            json={
                "project_id": test_project.id,
                "title": "Pending task",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.MEDIUM.value,
            },
        )
        assert create_response.status_code == 201

        response = await async_client.get(
            f"/api/v1/tasks?status={TaskStatus.PENDING.value}"
        )

        assert response.status_code == 200
        data = response.json()
        assert all(item["status"] == TaskStatus.PENDING.value for item in data["items"])

    @pytest.mark.asyncio
    async def test_list_tasks_pagination(self, async_client: AsyncClient, test_project):
        """Test task list pagination."""
        # Create multiple tasks
        for i in range(5):
            await async_client.post(
                "/api/v1/tasks",
                json={
                    "project_id": test_project.id,
                    "title": f"Task {i}",
                    "task_type": TaskType.KOL_SCREENING.value,
                    "priority": TaskPriority.LOW.value,
                },
            )

        response = await async_client.get("/api/v1/tasks?page=1&page_size=2")

        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert len(data["items"]) <= 2

    @pytest.mark.asyncio
    async def test_get_task_by_id(self, async_client: AsyncClient, test_project):
        """Test getting a task by ID."""
        # Create task
        create_response = await async_client.post(
            "/api/v1/tasks",
            json={
                "project_id": test_project.id,
                "title": "Test task",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.MEDIUM.value,
            },
        )
        task_id = create_response.json()["id"]

        response = await async_client.get(f"/api/v1/tasks/{task_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == "Test task"

    @pytest.mark.asyncio
    async def test_get_task_not_found(self, async_client: AsyncClient):
        """Test getting non-existent task."""
        response = await async_client.get("/api/v1/tasks/99999")

        assert response.status_code == 404
        assert "not found" in response.json()["message"].lower()

    @pytest.mark.asyncio
    async def test_update_task_title(self, async_client: AsyncClient, test_project):
        """Test updating task title."""
        # Create task
        create_response = await async_client.post(
            "/api/v1/tasks",
            json={
                "project_id": test_project.id,
                "title": "Original title",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.LOW.value,
            },
        )
        task_id = create_response.json()["id"]

        # Update task
        update_data = {"title": "Updated title"}
        response = await async_client.patch(f"/api/v1/tasks/{task_id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated title"

    @pytest.mark.asyncio
    async def test_update_task_progress(self, async_client: AsyncClient, test_project):
        """Test updating task progress."""
        # Create task
        create_response = await async_client.post(
            "/api/v1/tasks",
            json={
                "project_id": test_project.id,
                "title": "Task with progress",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.MEDIUM.value,
            },
        )
        task_id = create_response.json()["id"]

        # Update progress
        update_data = {"progress": 50}
        response = await async_client.patch(f"/api/v1/tasks/{task_id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["progress"] == 50

    @pytest.mark.asyncio
    async def test_update_task_status(self, async_client: AsyncClient, test_project):
        """Test updating task status via dedicated endpoint."""
        # Create task
        create_response = await async_client.post(
            "/api/v1/tasks",
            json={
                "project_id": test_project.id,
                "title": "Task to complete",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.HIGH.value,
            },
        )
        task_id = create_response.json()["id"]

        # Update status to completed
        status_data = {
            "status": TaskStatus.COMPLETED.value,
            "notes": "Task completed successfully",
        }
        response = await async_client.patch(
            f"/api/v1/tasks/{task_id}/status", json=status_data
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == TaskStatus.COMPLETED.value
        assert data["progress"] == 100
        assert data["completed_at"] is not None
        assert "completed successfully" in data["notes"]

    @pytest.mark.asyncio
    async def test_delete_task(self, async_client: AsyncClient, test_project):
        """Test deleting a task."""
        # Create task
        create_response = await async_client.post(
            "/api/v1/tasks",
            json={
                "project_id": test_project.id,
                "title": "Task to delete",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.LOW.value,
            },
        )
        task_id = create_response.json()["id"]

        # Delete task
        response = await async_client.delete(f"/api/v1/tasks/{task_id}")

        assert response.status_code == 204

        # Verify task is deleted
        get_response = await async_client.get(f"/api/v1/tasks/{task_id}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_task_statistics(self, async_client: AsyncClient, test_project):
        """Test getting task statistics."""
        # Create tasks with different statuses
        tasks_data = [
            {
                "project_id": test_project.id,
                "title": "Pending task",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.MEDIUM.value,
            },
            {
                "project_id": test_project.id,
                "title": "Another pending task",
                "task_type": TaskType.CONTENT_REVIEW.value,
                "priority": TaskPriority.HIGH.value,
            },
        ]

        for task_data in tasks_data:
            await async_client.post("/api/v1/tasks", json=task_data)

        response = await async_client.get("/api/v1/tasks/statistics/overview")

        assert response.status_code == 200
        data = response.json()
        assert "total_tasks" in data
        assert "pending" in data
        assert "by_type" in data
        assert "by_priority" in data
        assert data["total_tasks"] >= 2

    @pytest.mark.asyncio
    async def test_get_task_statistics_by_project(
        self, async_client: AsyncClient, test_project
    ):
        """Test getting task statistics filtered by project."""
        # Create tasks
        await async_client.post(
            "/api/v1/tasks",
            json={
                "project_id": test_project.id,
                "title": "Project task",
                "task_type": TaskType.KOL_SCREENING.value,
                "priority": TaskPriority.MEDIUM.value,
            },
        )

        response = await async_client.get(
            f"/api/v1/tasks/statistics/overview?project_id={test_project.id}"
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total_tasks"] >= 1
