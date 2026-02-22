"""Storage provider interface for file management abstraction."""

from abc import ABC, abstractmethod
from typing import BinaryIO


class StorageProvider(ABC):
    """Abstract storage provider for file operations."""

    @abstractmethod
    async def upload_file(self, file: BinaryIO, file_path: str) -> str:
        """
        Upload file to storage.
        
        Args:
            file: Binary file object
            file_path: Destination path for the file
            
        Returns:
            str: URL or path to the uploaded file
        """
        pass

    @abstractmethod
    async def download_file(self, file_path: str) -> bytes:
        """
        Download file from storage.
        
        Args:
            file_path: Path to the file
            
        Returns:
            bytes: File content
        """
        pass

    @abstractmethod
    async def delete_file(self, file_path: str) -> bool:
        """
        Delete file from storage.
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: Success status
        """
        pass

    @abstractmethod
    async def file_exists(self, file_path: str) -> bool:
        """
        Check if file exists in storage.
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if file exists
        """
        pass

    @abstractmethod
    async def get_file_url(self, file_path: str) -> str:
        """
        Get URL for file access.
        
        Args:
            file_path: Path to the file
            
        Returns:
            str: URL to access the file
        """
        pass
