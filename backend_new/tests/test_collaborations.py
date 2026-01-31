"""Tests for collaboration endpoints."""
import pytest
from httpx import AsyncClient
from datetime import date, timedelta
from decimal import Decimal

from app.models.collaboration import Collaboration


@pytest.fixture
async def test_collaboration(db_session, test_project, test_kol):
    """Create a test collaboration."""
    collaboration = Collaboration(
        project_id=test_project.id,
        kol_id=test_kol.id,
        cooperation_type="soft_placement",
        final_price=50000,
        platform="xiaohongshu",
        content_url="https://xiaohongshu.com/test123",
        published_at=date.today() - timedelta(days=10),
        views=10000,
        likes=850,
        comments=120,
        shares=45,
    )
    db_session.add(collaboration)
    await db_session.commit()
    await db_session.refresh(collaboration)
    return collaboration


@pytest.fixture
async def test_collaboration_with_review(db_session, test_project, test_kol):
    """Create a test collaboration with complete review."""
    collaboration = Collaboration(
        project_id=test_project.id,
        kol_id=test_kol.id,
        cooperation_type="hard_ad",
        final_price=80000,
        platform="douyin",
        published_at=date.today() - timedelta(days=30),
        views=50000,
        likes=4200,
        comments=580,
        shares=320,
        clicks=1200,
        conversions=85,
        revenue=Decimal("150000.00"),
        content_quality_rating=5,
        execution_rating=5,
        audience_feedback_rating=4,
        overall_satisfaction=5,
        review_text="Excellent collaboration with high ROI",
    )
    db_session.add(collaboration)
    await db_session.commit()
    await db_session.refresh(collaboration)
    return collaboration


class TestCollaborationAPI:
    """Test collaboration API endpoints."""

    @pytest.mark.asyncio
    async def test_create_collaboration(self, async_client: AsyncClient, test_project, test_kol):
        """Test creating a new collaboration."""
        collaboration_data = {
            "project_id": test_project.id,
            "kol_id": test_kol.id,
            "cooperation_type": "soft_placement",
            "final_price": 50000,
            "platform": "xiaohongshu",
            "published_at": str(date.today()),
        }

        response = await async_client.post("/api/v1/collaborations/", json=collaboration_data)
        assert response.status_code == 201
        data = response.json()
        assert data["project_id"] == test_project.id
        assert data["kol_id"] == test_kol.id
        assert data["cooperation_type"] == "soft_placement"
        assert data["final_price"] == 50000

    @pytest.mark.asyncio
    async def test_get_collaboration(self, async_client: AsyncClient, test_collaboration):
        """Test getting a collaboration by ID."""
        response = await async_client.get(f"/api/v1/collaborations/{test_collaboration.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_collaboration.id
        assert data["platform"] == "xiaohongshu"

    @pytest.mark.asyncio
    async def test_list_collaborations(self, async_client: AsyncClient, test_collaboration):
        """Test listing collaborations."""
        response = await async_client.get("/api/v1/collaborations/")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert data["total"] >= 1
        assert len(data["items"]) >= 1

    @pytest.mark.asyncio
    async def test_list_collaborations_by_project(
        self, async_client: AsyncClient, test_collaboration, test_project
    ):
        """Test filtering collaborations by project."""
        response = await async_client.get(
            "/api/v1/collaborations/", params={"project_id": test_project.id}
        )
        assert response.status_code == 200
        data = response.json()
        assert all(item["project_id"] == test_project.id for item in data["items"])

    @pytest.mark.asyncio
    async def test_list_collaborations_by_platform(
        self, async_client: AsyncClient, test_collaboration
    ):
        """Test filtering collaborations by platform."""
        response = await async_client.get(
            "/api/v1/collaborations/", params={"platform": "xiaohongshu"}
        )
        assert response.status_code == 200
        data = response.json()
        assert all(item["platform"] == "xiaohongshu" for item in data["items"])

    @pytest.mark.asyncio
    async def test_update_collaboration(self, async_client: AsyncClient, test_collaboration):
        """Test updating collaboration basic info."""
        update_data = {
            "final_price": 55000,
            "content_url": "https://xiaohongshu.com/updated123",
        }

        response = await async_client.patch(
            f"/api/v1/collaborations/{test_collaboration.id}", json=update_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["final_price"] == 55000
        assert data["content_url"] == "https://xiaohongshu.com/updated123"

    @pytest.mark.asyncio
    async def test_update_metrics(self, async_client: AsyncClient, test_collaboration):
        """Test updating collaboration metrics."""
        metrics_data = {
            "views": 20000,
            "likes": 1500,
            "comments": 250,
            "shares": 80,
        }

        response = await async_client.patch(
            f"/api/v1/collaborations/{test_collaboration.id}/metrics", json=metrics_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["views"] == 20000
        assert data["likes"] == 1500
        # Engagement rate should be auto-calculated
        assert data["engagement_rate"] is not None
        assert float(data["engagement_rate"]) > 0

    @pytest.mark.asyncio
    async def test_update_metrics_with_revenue(self, async_client: AsyncClient, test_collaboration):
        """Test updating metrics with revenue to calculate ROI."""
        metrics_data = {
            "revenue": 100000,
            "conversions": 50,
        }

        response = await async_client.patch(
            f"/api/v1/collaborations/{test_collaboration.id}/metrics", json=metrics_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["revenue"] == "100000.00"
        # ROI should be auto-calculated: (100000 - 50000) / 50000 * 100 = 100%
        assert data["roi"] is not None
        assert float(data["roi"]) == 100.0

    @pytest.mark.asyncio
    async def test_create_review(self, async_client: AsyncClient, test_collaboration):
        """Test creating a collaboration review."""
        review_data = {
            "content_quality_rating": 5,
            "execution_rating": 4,
            "audience_feedback_rating": 5,
            "overall_satisfaction": 5,
            "review_text": "Great collaboration, very professional",
        }

        response = await async_client.post(
            f"/api/v1/collaborations/{test_collaboration.id}/review", json=review_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["content_quality_rating"] == 5
        assert data["overall_satisfaction"] == 5
        assert "professional" in data["review_text"]

    @pytest.mark.asyncio
    async def test_delete_collaboration(self, async_client: AsyncClient, test_collaboration):
        """Test deleting a collaboration."""
        response = await async_client.delete(f"/api/v1/collaborations/{test_collaboration.id}")
        assert response.status_code == 204

        # Verify it's deleted
        response = await async_client.get(f"/api/v1/collaborations/{test_collaboration.id}")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_statistics(self, async_client: AsyncClient, test_collaboration_with_review):
        """Test getting collaboration statistics."""
        response = await async_client.get("/api/v1/collaborations/statistics/overview")
        assert response.status_code == 200
        data = response.json()
        
        assert "total_collaborations" in data
        assert data["total_collaborations"] >= 1
        assert "total_investment" in data
        assert data["total_investment"] > 0
        assert "by_platform" in data
        assert isinstance(data["by_platform"], dict)

    @pytest.mark.asyncio
    async def test_get_statistics_with_filters(
        self, async_client: AsyncClient, test_collaboration_with_review, test_project
    ):
        """Test getting filtered statistics."""
        response = await async_client.get(
            "/api/v1/collaborations/statistics/overview",
            params={"project_id": test_project.id}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_collaborations"] >= 0

    @pytest.mark.asyncio
    async def test_get_collaboration_not_found(self, async_client: AsyncClient):
        """Test getting non-existent collaboration."""
        response = await async_client.get("/api/v1/collaborations/99999")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_create_collaboration_invalid_project(self, async_client: AsyncClient, test_kol):
        """Test creating collaboration with invalid project ID."""
        collaboration_data = {
            "project_id": 99999,
            "kol_id": test_kol.id,
            "cooperation_type": "soft_placement",
            "final_price": 50000,
            "platform": "xiaohongshu",
            "published_at": str(date.today()),
        }

        response = await async_client.post("/api/v1/collaborations/", json=collaboration_data)
        assert response.status_code == 404
