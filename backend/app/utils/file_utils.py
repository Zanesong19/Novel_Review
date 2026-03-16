"""
File utility functions.
"""
import os
import zipfile
import tempfile
from pathlib import Path
from typing import AsyncGenerator, Iterator
from fastapi.responses import StreamingResponse
from io import BytesIO


def create_zip_stream(
    directory: Path,
    exclude_patterns: list = None
) -> Iterator[bytes]:
    """
    Create a ZIP file stream from a directory.
    
    Yields chunks of the ZIP file for streaming response.
    """
    exclude_patterns = exclude_patterns or ['.git', '__pycache__', '.DS_Store', 'Thumbs.db']
    
    # Use a BytesIO buffer for in-memory ZIP creation
    buffer = BytesIO()
    
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(directory):
            # Filter excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_patterns and not d.startswith('.')]
            
            for file in files:
                # Skip excluded files
                if file in exclude_patterns or file.startswith('.'):
                    continue
                
                file_path = Path(root) / file
                arcname = str(file_path.relative_to(directory))
                
                # Add file to ZIP
                try:
                    zipf.write(file_path, arcname)
                except Exception:
                    # Skip files that can't be read
                    continue
    
    # Get the ZIP data
    buffer.seek(0)
    while True:
        chunk = buffer.read(8192)  # 8KB chunks
        if not chunk:
            break
        yield chunk


def get_directory_size(directory: Path) -> dict:
    """
    Get total size and file count of a directory.
    """
    total_size = 0
    file_count = 0
    
    for root, dirs, files in os.walk(directory):
        # Skip hidden directories
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        
        for file in files:
            if file.startswith('.'):
                continue
            
            file_path = Path(root) / file
            try:
                total_size += file_path.stat().st_size
                file_count += 1
            except Exception:
                continue
    
    return {
        "size": total_size,
        "file_count": file_count,
        "size_formatted": format_file_size(total_size),
    }


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def get_file_type_icon(file_type: str) -> str:
    """
    Get icon name for file type.
    """
    icons = {
        'md': 'FileTextOutlined',
        'txt': 'FileOutlined',
        'html': 'FileHtmlOutlined',
    }
    return icons.get(file_type.lower(), 'FileOutlined')


def is_binary_file(file_path: Path) -> bool:
    """
    Check if a file is binary.
    """
    try:
        with open(file_path, 'rb') as f:
            chunk = f.read(8192)
            return b'\x00' in chunk
    except Exception:
        return True