"""
Refresh API routes.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict

from app.database import get_session
from app.services.scanner import FileScanner
from pydantic import BaseModel


router = APIRouter(prefix="/api/refresh", tags=["refresh"])


class RefreshResponse(BaseModel):
    """Refresh response model."""
    status: str
    stats: Dict[str, int]


@router.post("", response_model=RefreshResponse)
async def refresh_index(
    session: AsyncSession = Depends(get_session)
) -> RefreshResponse:
    """
    Refresh file index.
    
    Re-scans all projects and updates the database and FTS index.
    """
    scanner = FileScanner(session)
    
    try:
        stats = await scanner.refresh_index()
        return RefreshResponse(
            status="success",
            stats=stats,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to refresh index: {str(e)}"
        )


@router.post("/project/{project_id}", response_model=RefreshResponse)
async def refresh_project(
    project_id: int,
    session: AsyncSession = Depends(get_session)
) -> RefreshResponse:
    """
    Refresh a single project's file index.
    
    Re-scans the specified project and updates its files.
    """
    from sqlalchemy import select
    from app.models.database import Project
    
    result = await session.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    scanner = FileScanner(session)
    
    try:
        stats = await scanner._scan_project_files(project)
        await session.commit()
        return RefreshResponse(
            status="success",
            stats=stats,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to refresh project: {str(e)}"
        )