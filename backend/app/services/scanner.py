"""
File scanner service for scanning novel projects and files.

This service handles:
- Scanning directories for novel projects
- Parsing file metadata
- Building file trees
- Indexing content for FTS5 with Chinese tokenization
"""
import os
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.models.database import Project, File, init_fts, index_file_content, remove_file_from_fts
from app.config import settings
from app.utils.tokenizer import tokenize_chinese, is_chinese_text


class FileScanner:
    """Service for scanning and indexing novel files."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.allowed_extensions = settings.allowed_extensions
    
    async def scan_all_projects(self) -> List[Dict[str, Any]]:
        """
        Scan the novels directory for all projects.
        
        A project is defined as a top-level directory under novels_dir.
        Returns list of project info dictionaries.
        """
        projects = []
        novels_path = settings.novels_dir
        
        if not novels_path.exists():
            novels_path.mkdir(parents=True, exist_ok=True)
            return projects
        
        for project_dir in novels_path.iterdir():
            if project_dir.is_dir() and not project_dir.name.startswith('.'):
                project_info = await self._scan_project(project_dir)
                projects.append(project_info)
        
        return projects
    
    async def _scan_project(self, project_path: Path) -> Dict[str, Any]:
        """
        Scan a single project directory.
        
        Returns project info with file count.
        """
        file_count = 0
        for root, dirs, files in os.walk(project_path):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for file in files:
                if Path(file).suffix.lower() in self.allowed_extensions:
                    file_count += 1
        
        return {
            "name": project_path.name,
            "path": str(project_path),
            "file_count": file_count,
        }
    
    async def get_file_tree(self, project_id: int) -> List[Dict[str, Any]]:
        """
        Get the file tree for a project.
        
        Returns a tree structure suitable for Ant Design Tree component.
        """
        # Get project from database
        result = await self.session.execute(
            select(Project).where(Project.id == project_id)
        )
        project = result.scalar_one_or_none()
        
        if not project:
            return []
        
        # Get all files for this project
        result = await self.session.execute(
            select(File).where(File.project_id == project_id).order_by(File.path)
        )
        files = result.scalars().all()
        
        # Build tree structure
        tree = self._build_tree(files)
        return tree
    
    def _build_tree(self, files: List[File]) -> List[Dict[str, Any]]:
        """
        Build a tree structure from flat file list.
        
        Returns list of tree nodes for Ant Design Tree.
        """
        tree_map = {}  # path -> node
        root_nodes = []
        
        for file in files:
            parts = Path(file.path).parts
            current_path = ""
            parent_node = None
            
            for i, part in enumerate(parts):
                current_path = str(Path(current_path) / part) if current_path else part
                is_file = (i == len(parts) - 1)
                
                if current_path not in tree_map:
                    node = {
                        "key": current_path,
                        "title": part,
                    }
                    
                    if is_file:
                        # It's a file
                        node["isLeaf"] = True
                        node["type"] = file.file_type
                        node["file_id"] = file.id
                    else:
                        # It's a folder
                        node["children"] = []
                    
                    tree_map[current_path] = node
                    
                    # Add to parent or root
                    if parent_node:
                        parent_node["children"].append(node)
                    else:
                        root_nodes.append(node)
                else:
                    node = tree_map[current_path]
                
                if not is_file:
                    parent_node = node
        
        # Sort: folders first, then files, both alphabetically
        def sort_tree(nodes):
            for node in nodes:
                if "children" in node and node["children"]:
                    node["children"] = sort_tree(node["children"])
            
            # Sort: folders (have children) first, then files, both by title
            return sorted(nodes, key=lambda x: (x.get("isLeaf", False), x["title"].lower()))
        
        return sort_tree(root_nodes)
    
    async def read_file_content(self, file_id: int) -> Optional[Dict[str, Any]]:
        """
        Read file content by file ID.
        
        Returns file info with content, or None if not found.
        """
        result = await self.session.execute(
            select(File).where(File.id == file_id)
        )
        file = result.scalar_one_or_none()
        
        if not file:
            return None
        
        # Get project to resolve full path
        result = await self.session.execute(
            select(Project).where(Project.id == file.project_id)
        )
        project = result.scalar_one_or_none()
        
        if not project:
            return None
        
        # Read file content
        full_path = Path(project.path) / file.path
        
        if not full_path.exists():
            return None
        
        try:
            # Detect encoding and read content
            content = self._read_file_with_encoding(full_path)
            
            return {
                "id": file.id,
                "name": file.name,
                "path": file.path,
                "type": file.file_type,
                "size": file.size,
                "content": content,
            }
        except Exception as e:
            return None
    
    def _read_file_with_encoding(self, file_path: Path) -> str:
        """
        Read file content with automatic encoding detection.
        """
        import chardet
        
        with open(file_path, 'rb') as f:
            raw_data = f.read()
        
        # Detect encoding
        detected = chardet.detect(raw_data)
        encoding = detected.get('encoding', 'utf-8') or 'utf-8'
        
        # Try detected encoding, fall back to utf-8
        try:
            return raw_data.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            return raw_data.decode('utf-8', errors='replace')
    
    async def refresh_index(self) -> Dict[str, int]:
        """
        Refresh the entire file index.
        
        Scans all projects, updates database, and rebuilds FTS index.
        Returns stats about the refresh.
        """
        stats = {
            "projects_added": 0,
            "projects_updated": 0,
            "files_added": 0,
            "files_updated": 0,
            "files_removed": 0,
        }
        
        # Get existing projects
        result = await self.session.execute(select(Project))
        existing_projects = {p.path: p for p in result.scalars().all()}
        
        # Scan for projects
        scanned_projects = await self.scan_all_projects()
        
        for project_info in scanned_projects:
            project_path = project_info["path"]
            
            if project_path in existing_projects:
                # Update existing project
                project = existing_projects[project_path]
                project.file_count = project_info["file_count"]
                project.updated_at = datetime.utcnow()
                stats["projects_updated"] += 1
            else:
                # Create new project
                project = Project(
                    name=project_info["name"],
                    path=project_path,
                    file_count=project_info["file_count"],
                )
                self.session.add(project)
                await self.session.flush()
                stats["projects_added"] += 1
            
            # Scan files for this project
            file_stats = await self._scan_project_files(project)
            stats["files_added"] += file_stats["added"]
            stats["files_updated"] += file_stats["updated"]
            stats["files_removed"] += file_stats["removed"]
        
        # Remove projects that no longer exist
        scanned_paths = {p["path"] for p in scanned_projects}
        for path, project in existing_projects.items():
            if path not in scanned_paths:
                # Delete project (cascade will delete files)
                await self.session.execute(
                    delete(Project).where(Project.id == project.id)
                )
        
        await self.session.commit()
        return stats
    
    async def _scan_project_files(self, project: Project) -> Dict[str, int]:
        """
        Scan files for a project and update database.
        """
        stats = {"added": 0, "updated": 0, "removed": 0}
        project_path = Path(project.path)
        
        # Get existing files
        result = await self.session.execute(
            select(File).where(File.project_id == project.id)
        )
        existing_files = {f.path: f for f in result.scalars().all()}
        
        # Scan for files
        scanned_files = {}
        for root, dirs, files in os.walk(project_path):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for filename in files:
                file_path = Path(root) / filename
                ext = file_path.suffix.lower()
                
                if ext not in self.allowed_extensions:
                    continue
                
                relative_path = str(file_path.relative_to(project_path))
                scanned_files[relative_path] = file_path
        
        # Add or update files
        for relative_path, full_path in scanned_files.items():
            try:
                stat = full_path.stat()
                content_hash = self._compute_file_hash(full_path)
                
                if relative_path in existing_files:
                    # Check if file changed
                    file = existing_files[relative_path]
                    if file.content_hash != content_hash or file.size != stat.st_size:
                        # Update file
                        file.size = stat.st_size
                        file.content_hash = content_hash
                        file.updated_at = datetime.utcnow()
                        
                        # Update FTS index with tokenized content
                        content = self._read_file_with_encoding(full_path)
                        tokenized_content = tokenize_chinese(content)
                        await index_file_content(
                            self.session.connection(),
                            file.id,
                            full_path.name,
                            relative_path,
                            tokenized_content
                        )
                        stats["updated"] += 1
                else:
                    # Create new file
                    file = File(
                        project_id=project.id,
                        name=full_path.name,
                        path=relative_path,
                        file_type=ext.lstrip('.'),
                        size=stat.st_size,
                        content_hash=content_hash,
                    )
                    self.session.add(file)
                    await self.session.flush()
                    
                    # Add to FTS index with tokenized content
                    content = self._read_file_with_encoding(full_path)
                    tokenized_content = tokenize_chinese(content)
                    await index_file_content(
                        self.session.connection(),
                        file.id,
                        full_path.name,
                        relative_path,
                        tokenized_content
                    )
                    stats["added"] += 1
            except Exception as e:
                # Skip files that can't be read
                continue
        
        # Remove files that no longer exist
        for relative_path, file in existing_files.items():
            if relative_path not in scanned_files:
                await remove_file_from_fts(self.session.connection(), file.id)
                await self.session.delete(file)
                stats["removed"] += 1
        
        return stats
    
    def _compute_file_hash(self, file_path: Path) -> str:
        """
        Compute MD5 hash of file content for change detection.
        """
        hasher = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                hasher.update(chunk)
        return hasher.hexdigest()