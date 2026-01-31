"""Tests for ProjectKOLList API endpoints."""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project, ProjectStatus, ProjectType
from app.models.kol import KOL
from app.models.project_kol_list import ProjectKOLList, KOLStatus, KOLSource


class TestProjectKOLAPI:
    """Test cases for project-KOL association endpoints."""

    @pytest.fixture
    async def test_project(self, db_session: AsyncSession):
        """Create a test project."""
        project = Project(
            name="Test Campaign",
            type=ProjectType.BRAND_PROMOTION,
            platforms=["xiaohongshu"],
            status=ProjectStatus.DRAFT,
            created_by=1  # Use fixed user ID
        )
        db_session.add(project)
        await db_session.commit()
        await db_session.refresh(project)
        return project

    @pytest.fixture
    async def test_kol(self, db_session: AsyncSession):
        """Create a test KOL."""
        kol = KOL(
            name="Test KOL",
            primary_platform="xiaohongshu",
            tags=["skincare", "makeup"]
        )
        db_session.add(kol)
        await db_session.commit()
        await db_session.refresh(kol)
        return kol

    @pytest.fixture
    async def test_project_kol(self, db_session: AsyncSession, test_project, test_kol):
        """Create a test project-KOL association."""
        project_kol = ProjectKOLList(
            project_id=test_project.id,
            kol_id=test_kol.id,
            source=KOLSource.MANUAL,
            status=KOLStatus.PENDING,
            ai_score=85
        )
        db_session.add(project_kol)
        await db_session.commit()
        await db_session.refresh(project_kol)
        return project_kol

    async def test_add_kol_to_project(self, async_client: AsyncClient, auth_headers, test_project, test_kol):
        """Test adding a KOL to project."""
        response = await async_client.post(
            f"/api/v1/projects/{test_project.id}/kols",
            json={
                "kol_id": test_kol.id,
                "source": "manual",
                "ai_score": 90,
                "ai_recommendation": "strongly_recommend",
                "ai_reasoning": "High engagement rate"
            },
            headers=auth_headers
        )
        assert response.status_code == 201
        data = response.json()
        assert data["kol_id"] == test_kol.id
        assert data["project_id"] == test_project.id
        assert data["status"] == "pending"
        assert data["ai_score"] == 90

    async def test_add_duplicate_kol(self, async_client: AsyncClient, auth_headers, test_project_kol):
        """Test adding duplicate KOL to project."""
        response = await async_client.post(
            f"/api/v1/projects/{test_project_kol.project_id}/kols",
            json={
                "kol_id": test_project_kol.kol_id,
                "source": "manual"
            },
            headers=auth_headers
        )
        assert response.status_code == 422
        assert "already exists" in response.json()["message"].lower()

    async def test_list_project_kols(self, async_client: AsyncClient, auth_headers, test_project_kol):
        """Test listing KOLs in project."""
        response = await async_client.get(
            f"/api/v1/projects/{test_project_kol.project_id}/kols",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert len(data["items"]) >= 1
        assert data["items"][0]["id"] == test_project_kol.id

    async def test_list_project_kols_with_filters(self, async_client: AsyncClient, auth_headers, test_project_kol):
        """Test listing KOLs with status filter."""
        response = await async_client.get(
            f"/api/v1/projects/{test_project_kol.project_id}/kols",
            params={"status": "pending", "page": 1, "page_size": 10},
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert all(item["status"] == "pending" for item in data["items"])

    async def test_get_project_kol_detail(self, async_client: AsyncClient, auth_headers, test_project_kol):
        """Test getting project-KOL detail."""
        response = await async_client.get(
            f"/api/v1/projects/{test_project_kol.project_id}/kols/{test_project_kol.id}",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_project_kol.id
        assert data["kol_id"] == test_project_kol.kol_id
        assert data["status"] == test_project_kol.status.value

    async def test_update_project_kol_status(self, async_client: AsyncClient, auth_headers, test_project_kol):
        """Test updating project-KOL status (approval)."""
        response = await async_client.patch(
            f"/api/v1/projects/{test_project_kol.project_id}/kols/{test_project_kol.id}",
            json={
                "status": "approved",
                "internal_notes": "Good match for campaign"
            },
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "approved"
        assert data["internal_notes"] == "Good match for campaign"
        assert data["decision_maker"] is not None
        assert data["reviewed_at"] is not None

    async def test_reject_project_kol(self, async_client: AsyncClient, auth_headers, test_project_kol):
        """Test rejecting a KOL."""
        response = await async_client.patch(
            f"/api/v1/projects/{test_project_kol.project_id}/kols/{test_project_kol.id}",
            json={
                "status": "rejected",
                "rejected_reason": "Budget constraints"
            },
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "rejected"
        assert data["rejected_reason"] == "Budget constraints"

    async def test_batch_review_kols(self, async_client: AsyncClient, auth_headers, db_session: AsyncSession, test_project, test_kol):
        """Test batch reviewing multiple KOLs."""
        # Create multiple project-KOL associations
        kol_ids = []
        for i in range(3):
            kol = KOL(name=f"KOL {i}", primary_platform="xiaohongshu", tags=["style"])
            db_session.add(kol)
            await db_session.flush()
            
            project_kol = ProjectKOLList(
                project_id=test_project.id,
                kol_id=kol.id,
                source=KOLSource.MANUAL,
                status=KOLStatus.PENDING
            )
            db_session.add(project_kol)
            await db_session.flush()
            kol_ids.append(project_kol.id)
        await db_session.commit()

        # Batch approve
        response = await async_client.post(
            f"/api/v1/projects/{test_project.id}/kols/batch-review",
            json={
                "kol_ids": kol_ids,
                "status": "approved",
                "internal_notes": "Batch approved"
            },
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all(item["status"] == "approved" for item in data)
        assert all(item["internal_notes"] == "Batch approved" for item in data)

    async def test_remove_kol_from_project(self, async_client: AsyncClient, auth_headers, test_project_kol):
        """Test removing KOL from project."""
        response = await async_client.delete(
            f"/api/v1/projects/{test_project_kol.project_id}/kols/{test_project_kol.id}",
            headers=auth_headers
        )
        assert response.status_code == 204

        # Verify deletion
        get_response = await async_client.get(
            f"/api/v1/projects/{test_project_kol.project_id}/kols/{test_project_kol.id}",
            headers=auth_headers
        )
        assert get_response.status_code == 404

    async def test_add_kol_to_nonexistent_project(self, async_client: AsyncClient, auth_headers, test_kol):
        """Test adding KOL to non-existent project."""
        response = await async_client.post(
            "/api/v1/projects/99999/kols",
            json={
                "kol_id": test_kol.id,
                "source": "manual"
            },
            headers=auth_headers
        )
        assert response.status_code == 404

    async def test_add_nonexistent_kol_to_project(self, async_client: AsyncClient, auth_headers, test_project):
        """Test adding non-existent KOL to project."""
        response = await async_client.post(
            f"/api/v1/projects/{test_project.id}/kols",
            json={
                "kol_id": 99999,
                "source": "manual"
            },
            headers=auth_headers
        )
        assert response.status_code == 404
