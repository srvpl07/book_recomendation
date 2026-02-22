"""Review domain entity."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Review:
    """Review entity representing user feedback on a book."""

    id: Optional[int]
    user_id: int
    book_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        """Validate review entity."""
        if not 1 <= self.rating <= 5:
            raise ValueError("Rating must be between 1 and 5")


@dataclass
class UserPreference:
    """User preference entity for recommendation engine."""

    id: Optional[int]
    user_id: int
    preferred_authors: list[str]
    preferred_genres: list[str]
    preferred_tags: list[str]
    updated_at: datetime

    def add_author(self, author: str) -> None:
        """Add author to preferences."""
        if author not in self.preferred_authors:
            self.preferred_authors.append(author)

    def add_genre(self, genre: str) -> None:
        """Add genre to preferences."""
        if genre not in self.preferred_genres:
            self.preferred_genres.append(genre)
