"""
Application configuration settings.
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Novel Viewer API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Data directories
    novels_dir: Path = Path("/data/novels")  # Directory containing novel projects
    data_dir: Path = Path("/data/novel-data")  # Directory for SQLite database
    
    # Database
    database_url: str = "sqlite+aiosqlite:///./novel_viewer.db"
    
    # File settings
    allowed_extensions: set = {".md", ".txt", ".html"}
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    
    # Search settings
    search_results_limit: int = 100
    search_snippet_length: int = 200
    
    # Export settings
    export_chunk_size: int = 8192  # 8KB chunks for streaming
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure data directory exists
        self.data_dir.mkdir(parents=True, exist_ok=True)
        # Update database URL to use data directory
        if not self.database_url.startswith("sqlite"):
            return
        # Ensure novels directory exists
        self.novels_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()