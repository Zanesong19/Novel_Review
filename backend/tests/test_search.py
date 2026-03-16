"""
Tests for search API endpoints.
"""
import pytest
from httpx import AsyncClient


class TestSearchAPI:
    """Tests for search-related API endpoints."""
    
    @pytest.mark.asyncio
    async def test_search_empty_query(self, client: AsyncClient):
        """Test search with empty query."""
        response = await client.get("/api/search?q=")
        assert response.status_code == 422  # Validation error
    
    @pytest.mark.asyncio
    async def test_search_content(self, client: AsyncClient):
        """Test content search."""
        response = await client.get("/api/search?q=test&type=content")
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "total" in data
        assert data["query"] == "test"
        assert data["type"] == "content"
    
    @pytest.mark.asyncio
    async def test_search_filename(self, client: AsyncClient):
        """Test filename search."""
        response = await client.get("/api/search?q=test&type=filename")
        assert response.status_code == 200
        data = response.json()
        assert data["type"] == "filename"
    
    @pytest.mark.asyncio
    async def test_search_with_limit(self, client: AsyncClient):
        """Test search with limit parameter."""
        response = await client.get("/api/search?q=test&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert len(data["results"]) <= 10