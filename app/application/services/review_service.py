"""Review service with business logic for reviews and analysis."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status

from app.domain.entities.review import Review
from app.domain.interfaces.llm import LLMProvider
from app.domain.interfaces.repositories import BorrowRepository, ReviewRepository
from app.infrastructure.database.models import BookModel


class ReviewService:
    """Service for review management and sentiment analysis."""

    def __init__(
        self,
        review_repo: ReviewRepository,
        borrow_repo: BorrowRepository,
        llm: LLMProvider,
    ) -> None:
        """Initialize review service with dependencies."""
        self.review_repo = review_repo
        self.borrow_repo = borrow_repo
        self.llm = llm

    async def create_review(
        self,
        user_id: int,
        book_id: int,
        rating: int,
        comment: Optional[str],
    ) -> Review:
        """Create a review with validation."""
        # Check if user has borrowed the book
        has_borrowed = await self.borrow_repo.has_borrowed(user_id, book_id)
        
        if not has_borrowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only review books you have borrowed",
            )

        # Check if user already reviewed this book
        existing_review = await self.review_repo.get_by_user_and_book(user_id, book_id)
        if existing_review:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have already reviewed this book",
            )

        # Create review entity
        review = Review(
            id=None,
            user_id=user_id,
            book_id=book_id,
            rating=rating,
            comment=comment,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        review = await self.review_repo.create(review)

        # Trigger async review analysis
        from app.application.tasks.llm_tasks import analyze_book_reviews
        analyze_book_reviews.delay(book_id)  # type: ignore

        return review

    async def update_review(
        self,
        review_id: int,
        user_id: int,
        rating: Optional[int],
        comment: Optional[str],
    ) -> Review:
        """Update a review."""
        review = await self.review_repo.get_by_id(review_id)
        
        if not review:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found",
            )

        if review.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own reviews",
            )

        if rating is not None:
            review.rating = rating
        if comment is not None:
            review.comment = comment

        review.updated_at = datetime.utcnow()
        review = await self.review_repo.update(review)

        # Trigger async review analysis
        from app.application.tasks.llm_tasks import analyze_book_reviews
        analyze_book_reviews.delay(review.book_id)  # type: ignore

        return review

    async def get_book_reviews(self, book_id: int) -> list[Review]:
        """Get all reviews for a book."""
        return await self.review_repo.get_by_book(book_id)

    async def get_review_analysis(self, book_id: int, db_session) -> dict:  # type: ignore
        """Get aggregated review analysis for a book."""
        reviews = await self.review_repo.get_by_book(book_id)

        if not reviews:
            return {
                "book_id": book_id,
                "total_reviews": 0,
                "average_rating": 0.0,
                "consensus_summary": None,
            }

        # Calculate average rating
        total_rating = sum(review.rating for review in reviews)
        average_rating = total_rating / len(reviews)

        # Get stored consensus from book model
        from sqlalchemy import select
        result = await db_session.execute(select(BookModel).where(BookModel.id == book_id))
        book_model = result.scalar_one_or_none()
        consensus = book_model.review_analysis if book_model else None

        return {
            "book_id": book_id,
            "total_reviews": len(reviews),
            "average_rating": round(average_rating, 2),
            "consensus_summary": consensus,
        }

    async def delete_review(self, review_id: int, user_id: int) -> bool:
        """Delete a review."""
        review = await self.review_repo.get_by_id(review_id)
        
        if not review:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found",
            )

        if review.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own reviews",
            )

        book_id = review.book_id
        result = await self.review_repo.delete(review_id)

        # Trigger async review analysis
        from app.application.tasks.llm_tasks import analyze_book_reviews
        analyze_book_reviews.delay(book_id)  # type: ignore

        return result
