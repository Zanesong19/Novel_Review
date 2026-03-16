"""
Project management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database import get_session
from app.models.database import Project
from app.services.scanner import FileScanner
from pydantic import BaseModel


router = APIRouter(prefix="/api/projects", tags=["projects"])


class ProjectResponse(BaseModel):
    """Project response model."""
    id: int
    name: str
    path: str
    file_count: int
    updated_at: str | None = None

    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    """Project list response model."""
    projects: List[ProjectResponse]


@router.get("", response_model=ProjectListResponse)
async def list_projects(
    session: AsyncSession = Depends(get_session)
) -> ProjectListResponse:
    """
    Get all novel projects.
    
    Returns a list of all scanned projects with their metadata.
    """
    result = await session.execute(
        select(Project).order_by(Project.updated_at.desc())
    )
    projects = result.scalars().all()
    
    return ProjectListResponse(
        projects=[
            ProjectResponse(
                id=p.id,
                name=p.name,
                path=p.path,
                file_count=p.file_count,
                updated_at=p.updated_at.isoformat() if p.updated_at else None,
            )
            for p in projects
        ]
    )


@router.get("/{project_id}/files")
async def get_project_files(
    project_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Get file tree for a project.
    
    Returns a tree structure of all files in the project.
    """
    scanner = FileScanner(session)
    tree = await scanner.get_file_tree(project_id)
    
    if not tree:
        # Check if project exists
        result = await session.execute(
            select(Project).where(Project.id == project_id)
        )
        project = result.scalar_one_or_none()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
    
    return {"tree": tree}


@router.get("/{project_id}")
async def get_project(
    project_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Get project details.
    """
    result = await session.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return {
        "id": project.id,
        "name": project.name,
        "path": project.path,
        "file_count": project.file_count,
        "created_at": project.created_at.isoformat() if project.created_at else None,
        "updated_at": project.updated_at.isoformat() if project.updated_at else None,
    }