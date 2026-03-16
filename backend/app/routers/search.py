"""
Search API routes with Chinese tokenization support.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional, Literal

from app.database import get_session
from app.models.database import File, Project, search_fts, search_by_filename
from app.utils.tokenizer import tokenize_query, build_fts_query, is_chinese_text
from pydantic import BaseModel


router = APIRouter(prefix="/api/search", tags=["search"])


class SearchResultItem(BaseModel):
    """Search result item model."""
    file_id: int
    file_name: str
    file_path: str
    snippet: Optional[str] = None
    highlight: Optional[str] = None


class SearchResponse(BaseModel):
    """Search response model."""
    results: List[SearchResultItem]
    total: int
    query: str
    type: str
    tokens: Optional[List[str]] = None  # Show tokenized query for debugging


@router.get("", response_model=SearchResponse)
async def search(
    q: str = Query(..., min_length=1, description="Search query"),
    type: Literal["content", "filename"] = Query("content", description="Search type: content or filename"),
    limit: int = Query(100, ge=1, le=500, description="Maximum results"),
    session: AsyncSession = Depends(get_session)
) -> SearchResponse:
    """
    Search files by content or filename.
    
    Uses SQLite FTS5 for full-text search with Chinese tokenization.
    - `type=content`: Search in file contents (tokenized for Chinese)
    - `type=filename`: Search in file names
    
    For Chinese queries, jieba tokenization is applied to improve matching.
    """
    if not q or not q.strip():
        raise HTTPException(status_code=400, detail="Search query cannot be empty")
    
    # Clean query
    query = q.strip()
    
    # Tokenize query for Chinese support
    tokens = tokenize_query(query)
    
    # Build FTS5 query with tokenization
    fts_query = build_fts_query(query)
    
    if not fts_query:
        # If tokenization resulted in empty query, try original
        fts_query = query.replace('"', '""')
    
    # Get connection from session
    conn = await session.connection()
    
    search_results = []
    
    try:
        if type == "filename":
            # Search by filename - use simple query
            results = await search_by_filename(
                conn,
                fts_query,
                limit
            )
            search_results = [
                SearchResultItem(
                    file_id=r["file_id"],
                    file_name=r["file_name"],
                    file_path=r["file_path"],
                    snippet=None,
                    highlight=query,
                )
                for r in results
            ]
        else:
            # Search by content with tokenized query
            results = await search_fts(
                conn,
                fts_query,
                limit
            )
            search_results = [
                SearchResultItem(
                    file_id=r["file_id"],
                    file_name=r["file_name"],
                    file_path=r["file_path"],
                    snippet=r["snippet"],
                    highlight=query,
                )
                for r in results
            ]
    except Exception as e:
        # Handle FTS5 query errors
        # Try simpler query approach
        try:
            # Try with each token individually using OR
            if tokens:
                simple_query = ' OR '.join([f'"{t}"' for t in tokens if t])
            else:
                simple_query = f'"{query}"'
            
            if type == "filename":
                results = await search_by_filename(
                    conn,
                    simple_query,
                    limit
                )
            else:
                results = await search_fts(
                    conn,
                    simple_query,
                    limit
                )
            search_results = [
                SearchResultItem(
                    file_id=r["file_id"],
                    file_name=r["file_name"],
                    file_path=r["file_path"],
                    snippet=r.get("snippet"),
                    highlight=query,
                )
                for r in results
            ]
        except Exception:
            # If still failing, return empty results
            search_results = []
    
    return SearchResponse(
        results=search_results,
        total=len(search_results),
        query=q,
        type=type,
        tokens=tokens if is_chinese_text(query) else None,
    )