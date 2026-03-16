"""
Export API routes.
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pathlib import Path
import zipfile
import io

from app.database import get_session
from app.models.database import Project
from app.utils.file_utils import get_directory_size, create_zip_stream, format_file_size
from pydantic import BaseModel


router = APIRouter(prefix="/api/export", tags=["export"])


class ExportInfoResponse(BaseModel):
    """Export info response model."""
    project_id: int
    project_name: str
    file_count: int
    total_size: int
    total_size_formatted: str


@router.get("/{project_id}/info", response_model=ExportInfoResponse)
async def get_export_info(
    project_id: int,
    session: AsyncSession = Depends(get_session)
) -> ExportInfoResponse:
    """
    Get export info before downloading.
    
    Returns project size and file count.
    """
    result = await session.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project_path = Path(project.path)
    if not project_path.exists():
        raise HTTPException(status_code=404, detail="Project directory not found")
    
    size_info = get_directory_size(project_path)
    
    return ExportInfoResponse(
        project_id=project.id,
        project_name=project.name,
        file_count=size_info["file_count"],
        total_size=size_info["size"],
        total_size_formatted=size_info["size_formatted"],
    )


@router.get("/{project_id}")
async def export_project(
    project_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Export project as ZIP file.
    
    Streams the ZIP file for download.
    """
    result = await session.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project_path = Path(project.path)
    if not project_path.exists():
        raise HTTPException(status_code=404, detail="Project directory not found")
    
    # Create streaming response
    zip_filename = f"{project.name}.zip"
    
    return StreamingResponse(
        create_zip_stream(project_path),
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{zip_filename}"',
        }
    )