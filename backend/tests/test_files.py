"""
Tests for file API endpoints.
"""
import pytest
from httpx import AsyncClient

from app.models.database import Project, File


class TestFileAPI:
    """Tests for file-related API endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_file_not_found(self, client: AsyncClient):
        """Test getting a non-existent file."""
        response = await client.get("/api/files/999")
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_get_file_info_not_found(self, client: AsyncClient):
        """Test getting info for non-existent file."""
        response = await client.get("/api/files/999/info")
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_get_file_info(
        self,
        client: AsyncClient,
        test_session,
        sample_project_data,
        sample_file_data
    ):
        """Test getting file info."""
        # Create test project and file
        project = Project(**sample_project_data)
        test_session.add(project)
        await test_session.commit()
        await test_session.refresh(project)
        
        file = File(project_id=project.id, **sample_file_data)
        test_session.add(file)
        await test_session.commit()
        await test_session.refresh(file)
        
        response = await client.get(f"/api/files/{file.id}/info")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == sample_file_data["name"]
        assert data["path"] == sample_file_data["path"]