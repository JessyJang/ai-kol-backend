"""Tests for analytics endpoints."""
import pytest
from httpx import AsyncClient
from datetime import date, timedelta
from decimal import Decimal

from app.models.collaboration import Collaboration
from app.models.task import Task


@pytest.fixture
async def test_collaboration_for_analytics(db_session, test_project, test_kol):
    """Create test collaborations for analytics."""
    collaborations = [
        Collaboration(
            project_id=test_project.id,
            kol_id=test_kol.id,
            cooperation_type="soft_placement",
            final_price=50000,
            platform="xiaohongshu",
            published_at=date.today() - timedelta(days=30),
            views=15000,
            likes=1200,
            comments=180,
            shares=60,
            revenue=Decimal("80000"),
            roi=Decimal("60.00"),  # (80000 - 50000) / 50000 * 100 = 60%
            content_quality_rating=5,
            execution_rating=5,
            audience_feedback_rating=4,
            overall_satisfaction=5,
        ),
        Collaboration(
            project_id=test_project.id,
            kol_id=test_kol.id,
            cooperation_type="hard_ad",
            final_price=80000,
            platform="douyin",
            published_at=date.today() - timedelta(days=15),
            views=50000,
            likes=4200,
            comments=580,
            shares=320,
            revenue=Decimal("150000"),
            roi=Decimal("87.50"),  # (150000 - 80000) / 80000 * 100 = 87.5%
            content_quality_rating=5,
            execution_rating=4,
            audience_feedback_rating=5,
            overall_satisfaction=5,
        ),
    ]
    
    for collab in collaborations:
        db_session.add(collab)
    
    await db_session.commit()
    
    # Refresh to get updated data
    for collab in collaborations:
        await db_session.refresh(collab)
    
    return collaborations


@pytest.fixture
async def test_tasks_for_analytics(db_session, test_project, test_user):
    """Create test tasks for analytics."""
    tasks = [
        Task(
            project_id=test_project.id,
            creator_id=test_user.id,
            title="Task 1",
            status="completed",
            priority="high",
        ),
        Task(
            project_id=test_project.id,
            creator_id=test_user.id,
            title="Task 2",
            status="completed",
            priority="medium",
        ),
        Task(
            project_id=test_project.id,
            creator_id=test_user.id,
            title="Task 3",
            status="in_progress",
            priority="low",
        ),
    ]
    
    for task in tasks:
        db_session.add(task)
    
    await db_session.commit()
    return tasks


class TestAnalyticsAPI:
    """Test analytics API endpoints."""

    @pytest.mark.asyncio
    async def test_get_dashboard_overview(
        self, 
        async_client: AsyncClient, 
        test_project,
        test_kol,
        test_collaboration_for_analytics,
        test_tasks_for_analytics
    ):
        """Test getting dashboard overview."""
        response = await async_client.get("/api/v1/analytics/dashboard")
        assert response.status_code == 200
        data = response.json()
        
        assert "total_projects" in data
        assert "active_projects" in data
        assert "total_kols" in data
        assert "total_collaborations" in data
        assert "total_investment" in data
        assert "platform_distribution" in data
        
        assert data["total_projects"] >= 1
        assert data["total_kols"] >= 1
        assert data["total_collaborations"] >= 2
        assert data["total_investment"] >= 130000  # 50000 + 80000

    @pytest.mark.asyncio
    async def test_get_kol_analytics(
        self, async_client: AsyncClient, test_kol, test_collaboration_for_analytics
    ):
        """Test getting KOL analytics."""
        response = await async_client.get(f"/api/v1/analytics/kol/{test_kol.id}")
        assert response.status_code == 200
        data = response.json()
        
        assert data["kol_id"] == test_kol.id
        assert data["kol_name"] == test_kol.name
        assert "performance" in data
        
        performance = data["performance"]
        assert performance["total_collaborations"] >= 2
        assert performance["total_investment"] >= 130000
        assert performance["average_roi"] is not None
        assert performance["platforms"] is not None
        assert len(performance["platforms"]) >= 2

    @pytest.mark.asyncio
    async def test_get_kol_analytics_with_filters(
        self, async_client: AsyncClient, test_kol, test_collaboration_for_analytics, test_project
    ):
        """Test getting KOL analytics with filters."""
        response = await async_client.get(
            f"/api/v1/analytics/kol/{test_kol.id}",
            params={
                "project_id": test_project.id,
                "platform": "xiaohongshu"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        performance = data["performance"]
        assert "xiaohongshu" in performance["platforms"]

    @pytest.mark.asyncio
    async def test_get_project_analytics(
        self, 
        async_client: AsyncClient, 
        test_project, 
        test_collaboration_for_analytics,
        test_tasks_for_analytics
    ):
        """Test getting project analytics."""
        response = await async_client.get(f"/api/v1/analytics/project/{test_project.id}")
        assert response.status_code == 200
        data = response.json()
        
        assert data["project_id"] == test_project.id
        assert data["project_name"] == test_project.name
        assert "performance" in data
        assert "platform_breakdown" in data
        
        performance = data["performance"]
        assert performance["total_collaborations"] >= 2
        assert performance["total_spent"] >= 130000
        assert performance["budget_utilization"] is not None
        assert performance["completion_rate"] is not None
        
        # Check platform breakdown
        assert len(data["platform_breakdown"]) >= 2
        platforms = [p["platform"] for p in data["platform_breakdown"]]
        assert "xiaohongshu" in platforms
        assert "douyin" in platforms

    @pytest.mark.asyncio
    async def test_get_platform_comparison(
        self, async_client: AsyncClient, test_collaboration_for_analytics
    ):
        """Test getting platform comparison."""
        response = await async_client.get("/api/v1/analytics/platforms/comparison")
        assert response.status_code == 200
        data = response.json()
        
        assert "platforms" in data
        assert len(data["platforms"]) >= 2
        
        # Check platform metrics
        for platform_data in data["platforms"]:
            assert "platform" in platform_data
            assert "total_collaborations" in platform_data
            assert "total_investment" in platform_data
            assert platform_data["total_collaborations"] > 0
        
        # Check best platforms
        assert "best_roi_platform" in data
        assert "best_engagement_platform" in data
        assert "most_used_platform" in data

    @pytest.mark.asyncio
    async def test_get_platform_comparison_with_filters(
        self, async_client: AsyncClient, test_collaboration_for_analytics, test_project
    ):
        """Test getting platform comparison with filters."""
        response = await async_client.get(
            "/api/v1/analytics/platforms/comparison",
            params={"project_id": test_project.id}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "platforms" in data
        assert len(data["platforms"]) >= 0

    @pytest.mark.asyncio
    async def test_get_kol_analytics_not_found(self, async_client: AsyncClient):
        """Test getting analytics for non-existent KOL."""
        response = await async_client.get("/api/v1/analytics/kol/99999")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_project_analytics_not_found(self, async_client: AsyncClient):
        """Test getting analytics for non-existent project."""
        response = await async_client.get("/api/v1/analytics/project/99999")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_dashboard_with_no_data(self, async_client: AsyncClient, db_session):
        """Test dashboard overview with minimal data."""
        response = await async_client.get("/api/v1/analytics/dashboard")
        assert response.status_code == 200
        data = response.json()
        
        # Should return valid structure even with no data
        assert "total_projects" in data
        assert "total_investment" in data
        assert isinstance(data["platform_distribution"], dict)

    @pytest.mark.asyncio
    async def test_kol_analytics_date_filter(
        self, async_client: AsyncClient, test_kol, test_collaboration_for_analytics
    ):
        """Test KOL analytics with date filters."""
        start_date = (date.today() - timedelta(days=20)).isoformat()
        end_date = date.today().isoformat()
        
        response = await async_client.get(
            f"/api/v1/analytics/kol/{test_kol.id}",
            params={
                "start_date": start_date,
                "end_date": end_date
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Should only include collaborations within date range
        performance = data["performance"]
        assert performance["total_collaborations"] >= 1
