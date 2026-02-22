"""Tests for LLM and storage providers."""

import io
from datetime import datetime

import pytest

from app.infrastructure.llm.mock_provider import MockLLMProvider
from app.infrastructure.storage.local_storage import LocalStorageProvider


class TestMockLLMProvider:
    """Test mock LLM provider."""

    @pytest.mark.asyncio
    async def test_generate_summary(self) -> None:
        """Test summary generation."""
        provider = MockLLMProvider()
        
        content = "This is a test book about adventures and mysteries."
        summary = await provider.generate_summary(content, max_length=100)
        
        assert summary is not None
        assert len(summary) > 0
        assert "[MOCK SUMMARY]" in summary

    @pytest.mark.asyncio
    async def test_analyze_reviews(self) -> None:
        """Test review analysis."""
        provider = MockLLMProvider()
        
        reviews = [
            "Great book! Very engaging.",
            "Loved the characters and plot.",
            "Good read, would recommend.",
        ]
        
        analysis = await provider.analyze_reviews(reviews)
        
        assert analysis is not None
        assert "[MOCK ANALYSIS]" in analysis
        assert "3" in analysis  # Should mention 3 reviews

    @pytest.mark.asyncio
    async def test_extract_metadata(self) -> None:
        """Test metadata extraction."""
        provider = MockLLMProvider()
        
        content = "A fictional story about adventure and discovery."
        metadata = await provider.extract_metadata(content)
        
        assert "genres" in metadata
        assert "themes" in metadata
        assert "tags" in metadata
        assert isinstance(metadata["genres"], list)
        assert len(metadata["genres"]) > 0

    def test_is_available(self) -> None:
        """Test provider availability."""
        provider = MockLLMProvider()
        assert provider.is_available() is True


class TestLocalStorageProvider:
    """Test local storage provider."""

    @pytest.mark.asyncio
    async def test_upload_and_download_file(self, tmp_path) -> None:  # type: ignore
        """Test file upload and download."""
        provider = LocalStorageProvider(base_path=str(tmp_path))
        
        content = b"This is test file content."
        file_obj = io.BytesIO(content)
        
        # Upload
        file_path = await provider.upload_file(file_obj, "test/sample.txt")
        
        assert file_path == "test/sample.txt"
        
        # Download
        downloaded = await provider.download_file(file_path)
        
        assert downloaded == content

    @pytest.mark.asyncio
    async def test_file_exists(self, tmp_path) -> None:  # type: ignore
        """Test file existence check."""
        provider = LocalStorageProvider(base_path=str(tmp_path))
        
        # Initially doesn't exist
        exists = await provider.file_exists("nonexistent.txt")
        assert exists is False
        
        # Upload file
        content = b"Test content"
        file_obj = io.BytesIO(content)
        file_path = await provider.upload_file(file_obj, "exists.txt")
        
        # Now exists
        exists = await provider.file_exists(file_path)
        assert exists is True

    @pytest.mark.asyncio
    async def test_delete_file(self, tmp_path) -> None:  # type: ignore
        """Test file deletion."""
        provider = LocalStorageProvider(base_path=str(tmp_path))
        
        # Upload file
        content = b"Delete me"
        file_obj = io.BytesIO(content)
        file_path = await provider.upload_file(file_obj, "delete.txt")
        
        # Verify exists
        exists = await provider.file_exists(file_path)
        assert exists is True
        
        # Delete
        deleted = await provider.delete_file(file_path)
        assert deleted is True
        
        # Verify doesn't exist
        exists = await provider.file_exists(file_path)
        assert exists is False

    @pytest.mark.asyncio
    async def test_get_file_url(self, tmp_path) -> None:  # type: ignore
        """Test getting file URL."""
        provider = LocalStorageProvider(base_path=str(tmp_path))
        
        file_path = "test/file.txt"
        url = await provider.get_file_url(file_path)
        
        assert file_path in url
        assert str(tmp_path) in url
