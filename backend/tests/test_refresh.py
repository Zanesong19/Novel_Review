"""
Tests for refresh API endpoints.
"""
import pytest
from httpx import AsyncClient


class TestRefreshAPI:
    """Tests for refresh-related API endpoints."""
    
    @pytest.mark.asyncio
    async def test_refresh_index(self, client: AsyncClient):
        """Test refresh index endpoint."""
        response = await client.post("/api/refresh")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "stats" in data
    
    @pytest.mark.asyncio
    async def test_refresh_project_not_found(self, client: AsyncClient):
        """Test refresh for non-existent project."""
        response = await client.post("/api/refresh/project/999")
        assert response.status_code == 404