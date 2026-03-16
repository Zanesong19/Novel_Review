"""
Database models for Novel Viewer.

SQLAlchemy models for:
- Project: Novel project
- File: Individual file within a project
- FTS5: Full-text search virtual table
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Index, event, text
from sqlalchemy.orm import relationship, DeclarativeBase
from sqlalchemy.ext.asyncio import AsyncAttrs
from typing import Optional, List
import json


class Base(AsyncAttrs, DeclarativeBase):
    """Base class for all models."""
    pass


class Project(Base):
    """Novel project model."""
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, comment="Project name")
    path = Column(String(1024), nullable=False, unique=True, comment="Project directory path")
    file_count = Column(Integer, default=0, comment="Number of files in project")
    created_at = Column(DateTime, default=datetime.utcnow, comment="Record creation time")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Last update time")
    
    # Relationship
    files = relationship("File", back_populates="project", cascade="all, delete-orphan")
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "path": self.path,
            "file_count": self.file_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class File(Base):
    """File model within a project."""
    __tablename__ = "files"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False, comment="File name")
    path = Column(String(1024), nullable=False, comment="Relative path from project root")
    file_type = Column(String(10), nullable=False, comment="File extension (md, txt, html)")
    size = Column(Integer, default=0, comment="File size in bytes")
    content_hash = Column(String(64), nullable=True, comment="Content hash for change detection")
    created_at = Column(DateTime, default=datetime.utcnow, comment="Record creation time")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Last update time")
    
    # Relationship
    project = relationship("Project", back_populates="files")
    
    # Indexes
    __table_args__ = (
        Index("idx_files_project_id", "project_id"),
        Index("idx_files_path", "path"),
        Index("idx_files_name", "name"),
    )
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "project_id": self.project_id,
            "name": self.name,
            "path": self.path,
            "file_type": self.file_type,
            "size": self.size,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


# FTS5 virtual table is created via raw SQL in init_db
# This provides full-text search capabilities for file content
FTS_CREATE_SQL = """
CREATE VIRTUAL TABLE IF NOT EXISTS files_fts USING fts5(
    file_id,
    file_name,
    file_path,
    content,
    tokenize='unicode61'
);
"""


async def init_fts(conn):
    """Initialize FTS5 virtual table."""
    await conn.execute(text(FTS_CREATE_SQL))


async def index_file_content(conn, file_id: int, file_name: str, file_path: str, content: str):
    """Index file content for full-text search."""
    # Remove existing entry
    await conn.execute(
        text("DELETE FROM files_fts WHERE file_id = :file_id"),
        {"file_id": file_id}
    )
    # Insert new entry
    await conn.execute(
        text("INSERT INTO files_fts (file_id, file_name, file_path, content) VALUES (:file_id, :file_name, :file_path, :content)"),
        {"file_id": file_id, "file_name": file_name, "file_path": file_path, "content": content}
    )


async def remove_file_from_fts(conn, file_id: int):
    """Remove file from FTS index."""
    await conn.execute(
        text("DELETE FROM files_fts WHERE file_id = :file_id"),
        {"file_id": file_id}
    )


async def search_fts(conn, query: str, limit: int = 100) -> List[dict]:
    """
    Search files using FTS5 full-text search.
    
    Returns list of dicts with:
    - file_id: ID of the matching file
    - file_name: Name of the file
    - file_path: Path of the file
    - snippet: Context snippet with highlighted match
    """
    # Use FTS5 highlight function to get snippet with match
    # snippet() returns a snippet of the text with matches marked
    sql = text("""
    SELECT 
        file_id,
        file_name,
        file_path,
        snippet(files_fts, 3, '<mark>', '</mark>', '...', 20) as snippet
    FROM files_fts
    WHERE files_fts MATCH :query
    ORDER BY bm25(files_fts)
    LIMIT :limit
    """)
    result = await conn.execute(sql, {"query": query, "limit": limit})
    rows = result.fetchall()
    
    return [
        {
            "file_id": row[0],
            "file_name": row[1],
            "file_path": row[2],
            "snippet": row[3],
        }
        for row in rows
    ]


async def search_by_filename(conn, query: str, limit: int = 100) -> List[dict]:
    """
    Search files by name using FTS5.
    
    Returns list of dicts with file info.
    """
    # Search in file_name column
    sql = text("""
    SELECT 
        file_id,
        file_name,
        file_path
    FROM files_fts
    WHERE file_name MATCH :query
    ORDER BY bm25(files_fts)
    LIMIT :limit
    """)
    result = await conn.execute(sql, {"query": query, "limit": limit})
    rows = result.fetchall()
    
    return [
        {
            "file_id": row[0],
            "file_name": row[1],
            "file_path": row[2],
        }
        for row in rows
    ]