"""Local file system storage provider implementation."""

import os
from pathlib import Path
from typing import BinaryIO

from app.domain.interfaces.storage import StorageProvider


class LocalStorageProvider(StorageProvider):
    """Local filesystem storage implementation."""

    def __init__(self, base_path: str = "local_storage") -> None:
        """Initialize local storage."""
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    async def upload_file(self, file: BinaryIO, file_path: str) -> str:
        """Upload file to local storage."""
        full_path = self.base_path / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(full_path, "wb") as f:
            content = file.read()
            f.write(content)
        
        return file_path

    async def download_file(self, file_path: str) -> bytes:
        """Download file from local storage."""
        full_path = self.base_path / file_path
        
        if not full_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(full_path, "rb") as f:
            return f.read()

    async def delete_file(self, file_path: str) -> bool:
        """Delete file from local storage."""
        full_path = self.base_path / file_path
        
        try:
            if full_path.exists():
                os.remove(full_path)
                return True
            return False
        except OSError:
            return False

    async def file_exists(self, file_path: str) -> bool:
        """Check if file exists in local storage."""
        full_path = self.base_path / file_path
        return full_path.exists()

    async def get_file_url(self, file_path: str) -> str:
        """Get path to local file."""
        return str(self.base_path / file_path)
