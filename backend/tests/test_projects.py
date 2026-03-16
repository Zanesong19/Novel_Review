"""
Tests for project API endpoints.
"""
import pytest
from httpx import AsyncClient

from app.models.database import Project


class TestProjectAPI:
    """Tests for project-related API endpoints."""
    
    @pytest.mark.asyncio
    async def test_list_projects_empty(self, client: AsyncClient):
        """Test listing projects when none exist."""
        response = await client.get("/api/projects")
        assert response.status_code == 200
        data = response.json()
        assert "projects" in data
        assert len(data["projects"]) == 0
    
    @pytest.mark.asyncio
    async def test_list_projects_with_data(
        self, 
        client: AsyncClient, 
        test_session,
        sample_project_data
    ):
        """Test listing projects when projects exist."""
        # Create test project
        project = Project(**sample_project_data)
        test_session.add(project)
        await test_session.commit()
        
        response = await client.get("/api/projects")
        assert response.status_code == 200
        data = response.json()
        assert len(data["projects"]) == 1
        assert data["projects"][0]["name"] == sample_project_data["name"]
    
    @pytest.mark.asyncio
    async def test_get_project_not_found(self, client: AsyncClient):
        """Test getting a non-existent project."""
        response = await client.get("/api/projects/999")
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_get_project_files(
        self,
        client: AsyncClient,
        test_session,
        sample_project_data
    ):
        """Test getting project file tree."""
        # Create test project
        project = Project(**sample_project_data)
        test_session.add(project)
        await test_session.commit()
        await test_session.refresh(project)
        
        response = await client.get(f"/api/projects/{project.id}/files")
        assert response.status_code == 200
        data = response.json()
        assert "tree" in data
    
    @pytest.mark.asyncio
    async def test_get_project_files_not_found(self, client: AsyncClient):
        """Test getting files for non-existent project."""
        response = await client.get("/api/projects/999/files")
        assert response.status_code == 404