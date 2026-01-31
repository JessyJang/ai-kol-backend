"""Unit tests for KOL module."""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.schemas.kol import PlatformType, ContentStyle


@pytest.fixture
def sample_kol_data():
    """Sample KOL data for testing."""
    return {
        "name": "Test KOL",
        "primary_platform": PlatformType.XIAOHONGSHU,
        "bio": "Professional beauty and skincare reviewer",
        "tags": ["makeup", "skincare"],
        "content_style": ContentStyle.REVIEW,
        "commercial_degree": 7,
        "risk_flags": [],
    }


@pytest.mark.asyncio
class TestKOLAPI:
    """Test KOL API endpoints."""

    async def test_create_kol(self, async_client: AsyncClient, sample_kol_data):
        """Test creating a new KOL."""
        response = await async_client.post(
            "/api/v1/kols/",
            json=sample_kol_data,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_kol_data["name"]
        assert data["primary_platform"] == sample_kol_data["primary_platform"]
        assert data["bio"] == sample_kol_data["bio"]
        assert "id" in data
        assert "first_seen_at" in data
        return data["id"]

    async def test_create_duplicate_kol(self, async_client: AsyncClient, sample_kol_data):
        """Test creating a duplicate KOL (should succeed - duplicates allowed)."""
        # Create first KOL
        await async_client.post("/api/v1/kols/", json=sample_kol_data)
        
        # Create another with same name (should succeed)
        response = await async_client.post("/api/v1/kols/", json=sample_kol_data)
        assert response.status_code == 201

    async def test_get_kol(self, async_client: AsyncClient, sample_kol_data):
        """Test getting a KOL by ID."""
        # Create KOL
        create_response = await async_client.post("/api/v1/kols/", json=sample_kol_data)
        kol_id = create_response.json()["id"]
        
        # Get KOL
        response = await async_client.get(f"/api/v1/kols/{kol_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == kol_id
        assert data["name"] == sample_kol_data["name"]

    async def test_get_nonexistent_kol(self, async_client: AsyncClient):
        """Test getting a non-existent KOL."""
        response = await async_client.get("/api/v1/kols/99999")
        assert response.status_code == 404

    async def test_update_kol(self, async_client: AsyncClient, sample_kol_data):
        """Test updating a KOL."""
        # Create KOL
        create_response = await async_client.post("/api/v1/kols/", json=sample_kol_data)
        kol_id = create_response.json()["id"]
        
        # Update KOL
        update_data = {
            "name": "Updated KOL Name",
            "commercial_degree": 9,
            "bio": "Updated bio",
        }
        response = await async_client.put(
            f"/api/v1/kols/{kol_id}",
            json=update_data,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["commercial_degree"] == update_data["commercial_degree"]
        assert data["bio"] == update_data["bio"]

    async def test_delete_kol(self, async_client: AsyncClient, sample_kol_data):
        """Test deleting a KOL."""
        # Create KOL
        create_response = await async_client.post("/api/v1/kols/", json=sample_kol_data)
        kol_id = create_response.json()["id"]
        
        # Delete KOL
        response = await async_client.delete(f"/api/v1/kols/{kol_id}")
        assert response.status_code == 204
        
        # Verify deletion
        get_response = await async_client.get(f"/api/v1/kols/{kol_id}")
        assert get_response.status_code == 404

    async def test_list_kols(self, async_client: AsyncClient, sample_kol_data):
        """Test listing KOLs with pagination."""
        # Create multiple KOLs
        for i in range(3):
            kol_data = sample_kol_data.copy()
            kol_data["name"] = f"Test KOL {i}"
            await async_client.post("/api/v1/kols/", json=kol_data)
        
        # List KOLs
        response = await async_client.get("/api/v1/kols/", params={"page": 1, "page_size": 10})
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert len(data["items"]) >= 3

    async def test_list_kols_with_platform_filter(self, async_client: AsyncClient, sample_kol_data):
        """Test listing KOLs with platform filter."""
        # Create KOL
        await async_client.post("/api/v1/kols/", json=sample_kol_data)
        
        # List with platform filter
        response = await async_client.get(
            "/api/v1/kols/",
            params={
                "platform": PlatformType.XIAOHONGSHU.value,
                "page": 1,
                "page_size": 10,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert all(item["primary_platform"] == PlatformType.XIAOHONGSHU for item in data["items"])

    async def test_list_kols_with_search(self, async_client: AsyncClient, sample_kol_data):
        """Test listing KOLs with search."""
        # Create KOL with specific name
        kol_data = sample_kol_data.copy()
        kol_data["name"] = "Unique Search Name"
        await async_client.post("/api/v1/kols/", json=kol_data)
        
        # Search by name
        response = await async_client.get(
            "/api/v1/kols/",
            params={"search": "Unique", "page": 1, "page_size": 10},
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) >= 1
        assert "Unique" in data["items"][0]["name"]

    async def test_get_kol_detail_with_stats(self, async_client: AsyncClient, sample_kol_data):
        """Test getting KOL detail with statistics."""
        # Create KOL
        create_response = await async_client.post("/api/v1/kols/", json=sample_kol_data)
        kol_id = create_response.json()["id"]
        
        # Get detail with stats
        response = await async_client.get(f"/api/v1/kols/{kol_id}/detail")
        assert response.status_code == 200
        data = response.json()
        assert "stats" in data
        assert "collaboration_count" in data["stats"]
        assert "avg_roi" in data["stats"]

    async def test_get_kol_stats(self, async_client: AsyncClient, sample_kol_data):
        """Test getting KOL statistics separately."""
        # Create KOL
        create_response = await async_client.post("/api/v1/kols/", json=sample_kol_data)
        kol_id = create_response.json()["id"]
        
        # Get stats
        response = await async_client.get(f"/api/v1/kols/{kol_id}/stats")
        assert response.status_code == 200
        data = response.json()
        assert "collaboration_count" in data
        assert "avg_roi" in data
        assert "overall_rating" in data

    async def test_blacklist_kol(self, async_client: AsyncClient, sample_kol_data):
        """Test blacklisting a KOL."""
        # Create KOL
        create_response = await async_client.post("/api/v1/kols/", json=sample_kol_data)
        kol_id = create_response.json()["id"]
        
        # Update to blacklist
        update_data = {
            "is_blacklisted": True,
            "blacklist_reason": "Test reason",
        }
        response = await async_client.put(
            f"/api/v1/kols/{kol_id}",
            json=update_data,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_blacklisted"] is True
        assert data["blacklist_reason"] == "Test reason"

    async def test_validation_errors(self, async_client: AsyncClient):
        """Test validation errors."""
        # Missing required fields
        response = await async_client.post(
            "/api/v1/kols/",
            json={"name": "Test"},
        )
        assert response.status_code == 422
        
        # Invalid commercial_degree
        response = await async_client.post(
            "/api/v1/kols/",
            json={
                "name": "Test",
                "primary_platform": PlatformType.XIAOHONGSHU,
                "commercial_degree": 15,  # > 10
            },
        )
        assert response.status_code == 422

    async def test_tags_limit(self, async_client: AsyncClient, sample_kol_data):
        """Test tags array limit."""
        # Create KOL with too many tags
        kol_data = sample_kol_data.copy()
        kol_data["tags"] = [f"tag{i}" for i in range(25)]  # > 20 limit
        
        response = await async_client.post("/api/v1/kols/", json=kol_data)
        assert response.status_code == 422
