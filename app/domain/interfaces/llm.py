"""LLM provider interface for AI operations abstraction."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class LLMProvider(ABC):
    """Abstract LLM provider for AI operations."""

    @abstractmethod
    async def generate_summary(self, content: str, max_length: int = 500) -> str:
        """
        Generate summary of the given content.
        
        Args:
            content: Text content to summarize
            max_length: Maximum length of summary
            
        Returns:
            str: Generated summary
        """
        pass

    @abstractmethod
    async def analyze_reviews(
        self, reviews: list[str], previous_analysis: Optional[str] = None
    ) -> str:
        """
        Analyze reviews and generate consensus summary.
        
        Args:
            reviews: List of review texts
            previous_analysis: Previous analysis to update
            
        Returns:
            str: Rolling consensus analysis
        """
        pass

    @abstractmethod
    async def extract_metadata(self, content: str) -> dict[str, list[str]]:
        """
        Extract metadata like genres, themes, tags from content.
        
        Args:
            content: Text content to analyze
            
        Returns:
            dict: Extracted metadata with keys like 'genres', 'themes', 'tags'
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if LLM provider is available and ready.
        
        Returns:
            bool: True if provider is ready
        """
        pass
