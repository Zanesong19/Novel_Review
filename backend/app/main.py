"""
Novel Viewer API - Main Application Entry Point.

A FastAPI application for managing and viewing novel content.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import init_db, async_session
from app.routers import projects, files, search, export, refresh
from app.services.scanner import FileScanner


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    
    Initializes database and performs initial file scan on startup.
    """
    # Startup
    await init_db()
    
    # Perform initial scan
    async with async_session() as session:
        scanner = FileScanner(session)
        try:
            await scanner.refresh_index()
        except Exception as e:
            print(f"Warning: Initial scan failed: {e}")
    
    yield
    
    # Shutdown (if needed)
    pass


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    API for managing and viewing novel content.
    
    ## Features
    
    * **Projects**: Manage novel projects
    * **Files**: Browse and read files
    * **Search**: Full-text search using FTS5
    * **Export**: Download projects as ZIP
    
    ## Getting Started
    
    1. Place your novel directories in the configured novels directory
    2. Call `/api/refresh` to scan and index files
    3. Use `/api/projects` to list available projects
    4. Use `/api/projects/{id}/files` to browse files
    5. Use `/api/files/{id}` to read file content
    6. Use `/api/search` to search across all files
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(projects.router)
app.include_router(files.router)
app.include_router(search.router)
app.include_router(export.router)
app.include_router(refresh.router)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred",
            "error": str(exc) if settings.debug else None,
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )