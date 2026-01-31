"""Test cases for Content API."""
import pytest
from httpx import AsyncClient
from datetime import datetime, timezone, timedelta

from app.models.content import ContentType, ContentStatus


class TestContentAPI:
    """Test suite for Content API endpoints."""

    @pytest.mark.asyncio
    async def test_create_content_success(self, async_client: AsyncClient, test_project, test_project_kol, test_kol, test_user):
        """Test successful content creation."""
        content_data = {
            "project_id": test_project.id,
            "project_kol_id": test_project_kol.id,
            "kol_id": test_kol.id,
            "title": "Test Video Content",
            "description": "A test video about product review",
            "content_type": ContentType.VIDEO.value,
            "platform": "xiaohongshu",
            "scheduled_publish_date": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
            "tags": ["review", "product", "beauty"],
        }

        response = await async_client.post("/api/v1/contents/", json=content_data)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == content_data["title"]
        assert data["content_type"] == content_data["content_type"]
        assert data["status"] == ContentStatus.DRAFT.value
        assert data["is_published"] is False

    @pytest.mark.asyncio
    async def test_create_content_invalid_platform(self, async_client: AsyncClient, test_project, test_project_kol, test_kol):
        """Test content creation with invalid platform."""
        content_data = {
            "project_id": test_project.id,
            "project_kol_id": test_project_kol.id,
            "kol_id": test_kol.id,
            "title": "Test Content",
            "content_type": ContentType.VIDEO.value,
            "platform": "invalid_platform",
        }

        response = await async_client.post("/api/v1/contents/", json=content_data)
        assert response.status_code == 422  # FastAPI validation error

    @pytest.mark.asyncio
    async def test_get_content(self, async_client: AsyncClient, test_content):
        """Test getting content by ID."""
        response = await async_client.get(f"/api/v1/contents/{test_content.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_content.id
        assert data["title"] == test_content.title

    @pytest.mark.asyncio
    async def test_list_contents(self, async_client: AsyncClient, test_content):
        """Test listing contents."""
        response = await async_client.get("/api/v1/contents/")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert data["total"] >= 1

    @pytest.mark.asyncio
    async def test_list_contents_by_project(self, async_client: AsyncClient, test_content, test_project):
        """Test listing contents filtered by project."""
        response = await async_client.get(f"/api/v1/contents/?project_id={test_project.id}")
        assert response.status_code == 200
        data = response.json()
        assert all(item["project_id"] == test_project.id for item in data["items"])

    @pytest.mark.asyncio
    async def test_list_contents_by_status(self, async_client: AsyncClient, test_content):
        """Test listing contents filtered by status."""
        response = await async_client.get(f"/api/v1/contents/?status={ContentStatus.DRAFT.value}")
        assert response.status_code == 200
        data = response.json()
        assert all(item["status"] == ContentStatus.DRAFT.value for item in data["items"])

    @pytest.mark.asyncio
    async def test_update_content(self, async_client: AsyncClient, test_content):
        """Test updating content."""
        update_data = {
            "title": "Updated Content Title",
            "description": "Updated description",
            "content_url": "https://example.com/content/123",
        }

        response = await async_client.patch(f"/api/v1/contents/{test_content.id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["description"] == update_data["description"]
        assert data["content_url"] == update_data["content_url"]

    @pytest.mark.asyncio
    async def test_update_content_status_draft_to_pending(self, async_client: AsyncClient, test_content):
        """Test updating content status from draft to pending_review."""
        status_data = {
            "status": ContentStatus.PENDING_REVIEW.value,
            "notes": "Ready for review",
        }

        response = await async_client.patch(
            f"/api/v1/contents/{test_content.id}/status", json=status_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == ContentStatus.PENDING_REVIEW.value

    @pytest.mark.asyncio
    async def test_update_content_status_invalid_transition(self, async_client: AsyncClient, test_content):
        """Test invalid status transition."""
        # Try to go from DRAFT directly to PUBLISHED (should fail)
        status_data = {
            "status": ContentStatus.PUBLISHED.value,
        }

        response = await async_client.patch(
            f"/api/v1/contents/{test_content.id}/status", json=status_data
        )
        assert response.status_code == 422  # FastAPI validation error

    @pytest.mark.asyncio
    async def test_update_content_status_to_published(self, async_client: AsyncClient, test_approved_content):
        """Test updating content status to published."""
        publish_date = datetime.now(timezone.utc).isoformat()
        status_data = {
            "status": ContentStatus.PUBLISHED.value,
            "actual_publish_date": publish_date,
        }

        response = await async_client.patch(
            f"/api/v1/contents/{test_approved_content.id}/status", json=status_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == ContentStatus.PUBLISHED.value
        assert data["is_published"] is True
        assert data["actual_publish_date"] is not None

    @pytest.mark.asyncio
    async def test_update_content_metrics(self, async_client: AsyncClient, test_published_content):
        """Test updating content metrics."""
        metrics_data = {
            "metrics": {
                "views": 10000,
                "likes": 850,
                "comments": 120,
                "shares": 45,
            }
        }

        response = await async_client.patch(
            f"/api/v1/contents/{test_published_content.id}/metrics", json=metrics_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["metrics"]["views"] == 10000
        assert data["metrics"]["likes"] == 850
        assert data["total_engagement"] == 850 + 120 + 45  # likes + comments + shares
        assert data["engagement_rate"] > 0

    @pytest.mark.asyncio
    async def test_update_metrics_invalid_keys(self, async_client: AsyncClient, test_published_content):
        """Test updating metrics with invalid keys."""
        metrics_data = {
            "metrics": {
                "views": 1000,
                "invalid_metric": 100,
            }
        }

        response = await async_client.patch(
            f"/api/v1/contents/{test_published_content.id}/metrics", json=metrics_data
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_delete_content(self, async_client: AsyncClient, test_content):
        """Test deleting content."""
        content_id = test_content.id
        response = await async_client.delete(f"/api/v1/contents/{content_id}")
        assert response.status_code == 204

        # Verify content is deleted
        get_response = await async_client.get(f"/api/v1/contents/{content_id}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_content_statistics(self, async_client: AsyncClient, test_published_content):
        """Test getting content statistics."""
        response = await async_client.get("/api/v1/contents/statistics/overview")
        assert response.status_code == 200
        data = response.json()
        assert "total_contents" in data
        assert "by_status" in data
        assert "by_type" in data
        assert "by_platform" in data
        assert data["total_contents"] >= 1

    @pytest.mark.asyncio
    async def test_get_statistics_by_project(self, async_client: AsyncClient, test_published_content, test_project):
        """Test getting content statistics filtered by project."""
        response = await async_client.get(f"/api/v1/contents/statistics/overview?project_id={test_project.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["total_contents"] >= 1
