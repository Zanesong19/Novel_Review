"""
File management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.database import get_session
from app.models.database import File, Project
from app.services.scanner import FileScanner
from app.utils.file_utils import get_directory_size, create_zip_stream, format_file_size
from fastapi.responses import StreamingResponse
from pathlib import Path
import zipfile
import io

from pydantic import BaseModel


router = APIRouter(prefix="/api/files", tags=["files"])


class FileContentResponse(BaseModel):
    """File content response model."""
    id: int
    name: str
    path: str
    type: str
    size: int
    content: str


class FileInfoResponse(BaseModel):
    """File info response model."""
    id: int
    name: str
    path: str
    type: str
    size: int


@router.get("/{file_id}", response_model=FileContentResponse)
async def get_file_content(
    file_id: int,
    session: AsyncSession = Depends(get_session)
) -> FileContentResponse:
    """
    Get file content by ID.
    
    Returns the file content for reading.
    """
    scanner = FileScanner(session)
    file_data = await scanner.read_file_content(file_id)
    
    if not file_data:
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileContentResponse(**file_data)


@router.get("/{file_id}/info", response_model=FileInfoResponse)
async def get_file_info(
    file_id: int,
    session: AsyncSession = Depends(get_session)
) -> FileInfoResponse:
    """
    Get file metadata without content.
    """
    result = await session.execute(
        select(File).where(File.id == file_id)
    )
    file = result.scalar_one_or_none()
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileInfoResponse(
        id=file.id,
        name=file.name,
        path=file.path,
        type=file.file_type,
        size=file.size,
    )