"""Mock LLM provider for testing without actual LLM."""

from __future__ import annotations

from typing import Optional

from app.domain.interfaces.llm import LLMProvider


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing and development."""

    def is_available(self) -> bool:
        """Mock is always available."""
        return True

    async def generate_summary(self, content: str, max_length: int = 500) -> str:
        """Generate mock summary."""
        content_preview = content[:200] if len(content) > 200 else content
        return f"[MOCK SUMMARY] This book contains: {content_preview}... (truncated)"

    async def analyze_reviews(
        self, reviews: list[str], previous_analysis: Optional[str] = None
    ) -> str:
        """Generate mock review analysis."""
        review_count = len(reviews)
        if previous_analysis:
            return f"[MOCK ANALYSIS] Updated with {review_count} new reviews. {previous_analysis}"
        return f"[MOCK ANALYSIS] Analyzed {review_count} reviews. Readers find this book engaging."

    async def extract_metadata(self, content: str) -> dict[str, list[str]]:
        """Extract mock metadata."""
        return {
            "genres": ["fiction", "general"],
            "themes": ["adventure", "discovery"],
            "tags": ["engaging", "well-written"],
        }
