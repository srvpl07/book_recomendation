"""MinIO storage provider implementation."""

import io
from typing import BinaryIO

from minio import Minio
from minio.error import S3Error

from app.core.config import settings
from app.domain.interfaces.storage import StorageProvider


class MinIOStorageProvider(StorageProvider):
    """MinIO (S3-compatible) storage implementation."""

    def __init__(self) -> None:
        """Initialize MinIO client."""
        self.client = Minio(
            endpoint=settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
        self.bucket_name = settings.minio_bucket
        self._ensure_bucket()

    def _ensure_bucket(self) -> None:
        """Ensure bucket exists, create if not."""
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
        except S3Error as e:
            print(f"MinIO bucket error: {e}")

    async def upload_file(self, file: BinaryIO, file_path: str) -> str:
        """Upload file to MinIO."""
        try:
            # Read file content
            content = file.read()
            file_size = len(content)
            
            # Upload to MinIO
            self.client.put_object(
                bucket_name=self.bucket_name,
                object_name=file_path,
                data=io.BytesIO(content),
                length=file_size,
            )
            
            return file_path
        except S3Error as e:
            raise RuntimeError(f"Failed to upload file to MinIO: {e}")

    async def download_file(self, file_path: str) -> bytes:
        """Download file from MinIO."""
        try:
            response = self.client.get_object(self.bucket_name, file_path)
            content = response.read()
            response.close()
            response.release_conn()
            return content
        except S3Error as e:
            raise RuntimeError(f"Failed to download file from MinIO: {e}")

    async def delete_file(self, file_path: str) -> bool:
        """Delete file from MinIO."""
        try:
            self.client.remove_object(self.bucket_name, file_path)
            return True
        except S3Error:
            return False

    async def file_exists(self, file_path: str) -> bool:
        """Check if file exists in MinIO."""
        try:
            self.client.stat_object(self.bucket_name, file_path)
            return True
        except S3Error:
            return False

    async def get_file_url(self, file_path: str) -> str:
        """Get presigned URL for file access."""
        try:
            url = self.client.presigned_get_object(self.bucket_name, file_path)
            return url
        except S3Error as e:
            raise RuntimeError(f"Failed to generate URL: {e}")
