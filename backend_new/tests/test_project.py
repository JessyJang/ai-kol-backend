"""Tests for Project API endpoints."""
import pytest
from httpx import AsyncClient
from datetime import date, timedelta

from app.models.project import ProjectType, ProjectStatus


class TestProjectAPI:
    """Test cases for Project API."""

    @pytest.mark.asyncio
    async def test_create_project(self, async_client: AsyncClient, auth_headers):
        """Test creating a new project."""
        project_data = {
            "name": "Spring Campaign 2026",
            "type": ProjectType.BRAND_PROMOTION,
            "platforms": ["xiaohongshu", "douyin"],
            "budget_min": 50000,
            "budget_max": 100000,
            "target_audience": {
                "age": [18, 35],
                "gender": "F",
                "interests": ["beauty", "fashion"],
            },
            "content_requirements": "Focus on natural makeup looks",
            "start_date": str(date.today()),
            "deadline": str(date.today() + timedelta(days=30)),
            "success_criteria": {"exposure": 5000000, "conversion": 1000},
        }

        response = await async_client.post(
            "/api/v1/projects/", json=project_data, headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == project_data["name"]
        assert data["type"] == project_data["type"]
        assert data["status"] == ProjectStatus.DRAFT
        assert data["budget_min"] == project_data["budget_min"]
        assert "id" in data
        assert "created_at" in data

    @pytest.mark.asyncio
    async def test_create_project_invalid_budget(self, async_client: AsyncClient, auth_headers):
        """Test creating project with invalid budget range."""
        project_data = {
            "name": "Invalid Budget Project",
            "type": ProjectType.SALES_CAMPAIGN,
            "platforms": ["douyin"],
            "budget_min": 100000,
            "budget_max": 50000,  # Less than min
        }

        response = await async_client.post(
            "/api/v1/projects/", json=project_data, headers=auth_headers
        )

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_get_project(self, async_client: AsyncClient, auth_headers, sample_project):
        """Test getting a project by ID."""
        response = await async_client.get(
            f"/api/v1/projects/{sample_project.id}", headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_project.id
        assert data["name"] == sample_project.name

    @pytest.mark.asyncio
    async def test_get_project_not_found(self, async_client: AsyncClient, auth_headers):
        """Test getting non-existent project."""
        response = await async_client.get(
            "/api/v1/projects/99999", headers=auth_headers
        )

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_project(self, async_client: AsyncClient, auth_headers, sample_project):
        """Test updating a project."""
        update_data = {
            "name": "Updated Campaign Name",
            "budget_max": 150000,
        }

        response = await async_client.put(
            f"/api/v1/projects/{sample_project.id}",
            json=update_data,
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["budget_max"] == update_data["budget_max"]

    @pytest.mark.asyncio
    async def test_delete_project(self, async_client: AsyncClient, auth_headers, sample_project):
        """Test deleting a project."""
        response = await async_client.delete(
            f"/api/v1/projects/{sample_project.id}", headers=auth_headers
        )

        assert response.status_code == 204

        # Verify deletion
        get_response = await async_client.get(
            f"/api/v1/projects/{sample_project.id}", headers=auth_headers
        )
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_list_projects(self, async_client: AsyncClient, auth_headers, sample_project):
        """Test listing projects with pagination."""
        response = await async_client.get(
            "/api/v1/projects/?page=1&page_size=10", headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert data["page"] == 1
        assert len(data["items"]) > 0

    @pytest.mark.asyncio
    async def test_filter_projects_by_status(
        self, async_client: AsyncClient, auth_headers, sample_project
    ):
        """Test filtering projects by status."""
        response = await async_client.get(
            f"/api/v1/projects/?status={ProjectStatus.DRAFT}", headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all(item["status"] == ProjectStatus.DRAFT for item in data["items"])

    @pytest.mark.asyncio
    async def test_filter_projects_by_type(
        self, async_client: AsyncClient, auth_headers, sample_project
    ):
        """Test filtering projects by type."""
        response = await async_client.get(
            f"/api/v1/projects/?type={sample_project.type}", headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all(item["type"] == sample_project.type for item in data["items"])

    @pytest.mark.asyncio
    async def test_search_projects(
        self, async_client: AsyncClient, auth_headers, sample_project
    ):
        """Test searching projects by name."""
        search_term = sample_project.name[:5]
        response = await async_client.get(
            f"/api/v1/projects/?search={search_term}", headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) > 0
        assert any(search_term.lower() in item["name"].lower() for item in data["items"])

    @pytest.mark.asyncio
    async def test_update_project_status(
        self, async_client: AsyncClient, auth_headers, sample_project
    ):
        """Test updating project status."""
        new_status = ProjectStatus.EXECUTING
        response = await async_client.patch(
            f"/api/v1/projects/{sample_project.id}/status?status={new_status}",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == new_status

    @pytest.mark.asyncio
    async def test_get_project_detail(
        self, async_client: AsyncClient, auth_headers, sample_project
    ):
        """Test getting project with statistics."""
        response = await async_client.get(
            f"/api/v1/projects/{sample_project.id}/detail", headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "stats" in data
        assert "total_kols" in data["stats"]
        assert "total_tasks" in data["stats"]
        assert "total_spent" in data["stats"]

    @pytest.mark.asyncio
    async def test_get_project_stats(
        self, async_client: AsyncClient, auth_headers, sample_project
    ):
        """Test getting project statistics."""
        response = await async_client.get(
            f"/api/v1/projects/{sample_project.id}/stats", headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "total_kols" in data
        assert "total_tasks" in data
        assert "kols_by_status" in data
        assert "tasks_by_status" in data
        assert isinstance(data["total_kols"], int)
        assert isinstance(data["total_tasks"], int)
