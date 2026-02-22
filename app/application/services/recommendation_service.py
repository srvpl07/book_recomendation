"""Recommendation service with ML-based book recommendations."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.domain.entities.review import UserPreference
from app.domain.interfaces.repositories import BookRepository, BorrowRepository, ReviewRepository, UserPreferenceRepository


class RecommendationService:
    """Service for ML-based book recommendations."""

    def __init__(
        self,
        book_repo: BookRepository,
        borrow_repo: BorrowRepository,
        review_repo: ReviewRepository,
        preference_repo: UserPreferenceRepository,
    ) -> None:
        """Initialize recommendation service with repositories."""
        self.book_repo = book_repo
        self.borrow_repo = borrow_repo
        self.review_repo = review_repo
        self.preference_repo = preference_repo

    async def get_recommendations(self, user_id: int, limit: int = 10) -> list[dict]:
        """
        Generate personalized book recommendations using hybrid approach:
        1. Content-based filtering (based on user preferences)
        2. Collaborative filtering (based on similar user behavior)
        """
        # Get user preferences
        preferences = await self.preference_repo.get_by_user(user_id)
        
        # Get all books
        all_books = await self.book_repo.list_all(skip=0, limit=1000)
        
        # Get user's borrowing history
        user_borrows = await self.borrow_repo.get_user_borrows(user_id)
        borrowed_book_ids = {borrow.book_id for borrow in user_borrows}

        # Filter out already borrowed books
        candidate_books = [book for book in all_books if book.id not in borrowed_book_ids]

        if not candidate_books:
            return []

        # Update preferences based on borrowing history
        await self._update_preferences_from_history(user_id, user_borrows, preferences)

        # Score books using content-based filtering
        scored_books = []
        for book in candidate_books:
            score = self._calculate_content_score(book, preferences)
            
            # Add collaborative filtering bonus
            collab_score = await self._calculate_collaborative_score(book.id, user_id)  # type: ignore
            
            final_score = score + (collab_score * 0.3)  # Weighted combination
            
            reason = self._generate_recommendation_reason(book, preferences, score, collab_score)
            
            scored_books.append({
                "book_id": book.id,
                "title": book.title,
                "author": book.author,
                "score": final_score,
                "reason": reason,
            })

        # Sort by score and return top recommendations
        scored_books.sort(key=lambda x: x["score"], reverse=True)
        return scored_books[:limit]

    def _calculate_content_score(
        self, 
        book, 
        preferences: Optional[UserPreference]
    ) -> float:
        """Calculate content-based recommendation score."""
        if not preferences:
            return 0.5  # Neutral score

        score = 0.0

        # Author matching (high weight)
        if book.author in preferences.preferred_authors:
            score += 3.0

        # Genre matching from summary
        if book.summary:
            summary_lower = book.summary.lower()
            for genre in preferences.preferred_genres:
                if genre.lower() in summary_lower:
                    score += 1.5

            # Tag matching
            for tag in preferences.preferred_tags:
                if tag.lower() in summary_lower:
                    score += 1.0

        return score

    async def _calculate_collaborative_score(self, book_id: int, user_id: int) -> float:
        """Calculate collaborative filtering score based on similar users."""
        # Get reviews for this book
        book_reviews = await self.review_repo.get_by_book(book_id)
        
        if not book_reviews:
            return 0.0

        # Calculate average rating as simple collaborative signal
        avg_rating = sum(review.rating for review in book_reviews) / len(book_reviews)
        
        # Normalize to 0-1 range
        return (avg_rating - 1) / 4  # Rating is 1-5, normalize to 0-1

    async def _update_preferences_from_history(
        self,
        user_id: int,
        borrows,  # type: ignore
        preferences: Optional[UserPreference],
    ) -> None:
        """Update user preferences based on borrowing history."""
        if not borrows:
            return

        # Create preferences if they don't exist
        if not preferences:
            preferences = UserPreference(
                id=None,
                user_id=user_id,
                preferred_authors=[],
                preferred_genres=[],
                preferred_tags=[],
                updated_at=datetime.utcnow(),
            )
            preferences = await self.preference_repo.create(preferences)
            return

        # Extract authors from borrowed books
        for borrow in borrows:
            book = await self.book_repo.get_by_id(borrow.book_id)
            if book and book.author not in preferences.preferred_authors:
                preferences.add_author(book.author)

        # Update preferences
        await self.preference_repo.update(preferences)

    def _generate_recommendation_reason(
        self,
        book,  # type: ignore
        preferences: Optional[UserPreference],
        content_score: float,
        collab_score: float,
    ) -> str:
        """Generate human-readable recommendation reason."""
        reasons = []

        if preferences:
            if book.author in preferences.preferred_authors:
                reasons.append(f"by your favorite author {book.author}")
            
            if book.summary:
                matching_genres = [
                    genre for genre in preferences.preferred_genres
                    if genre.lower() in book.summary.lower()
                ]
                if matching_genres:
                    reasons.append(f"matches your interest in {', '.join(matching_genres[:2])}")

        if collab_score > 0.7:
            reasons.append("highly rated by other readers")
        elif collab_score > 0.5:
            reasons.append("well-received by the community")

        if not reasons:
            return "popular in the library"

        return "; ".join(reasons)
