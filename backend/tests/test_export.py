"""
Tests for export API endpoints.
"""
import pytest
from httpx import AsyncClient

from app.models.database import Project


class TestExportAPI:
    """Tests for export-related API endpoints."""
    
    @pytest.mark.asyncio
    async def test_export_info_not_found(self, client: AsyncClient):
        """Test export info for non-existent project."""
        response = await client.get("/api/export/999/info")
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_export_not_found(self, client: AsyncClient):
        """Test export for non-existent project."""
        response = await client.get("/api/export/999")
        assert response.status_code == 404