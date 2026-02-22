"""Review repository implementation using SQLAlchemy."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.review import Review
from app.domain.interfaces.repositories import ReviewRepository
from app.infrastructure.database.models import ReviewModel


class SQLAlchemyReviewRepository(ReviewRepository):
    """SQLAlchemy implementation of ReviewRepository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.session = session

    async def create(self, review: Review) -> Review:
        """Create a new review."""
        db_review = ReviewModel(
            user_id=review.user_id,
            book_id=review.book_id,
            rating=review.rating,
            comment=review.comment,
        )
        self.session.add(db_review)
        await self.session.flush()
        return self._to_entity(db_review)

    async def get_by_id(self, review_id: int) -> Optional[Review]:
        """Get review by ID."""
        result = await self.session.execute(select(ReviewModel).where(ReviewModel.id == review_id))
        db_review = result.scalar_one_or_none()
        return self._to_entity(db_review) if db_review else None

    async def get_by_book(self, book_id: int) -> list[Review]:
        """Get all reviews for a book."""
        result = await self.session.execute(
            select(ReviewModel)
            .where(ReviewModel.book_id == book_id)
            .order_by(ReviewModel.created_at.desc())
        )
        db_reviews = result.scalars().all()
        return [self._to_entity(db_review) for db_review in db_reviews]

    async def get_by_user_and_book(self, user_id: int, book_id: int) -> Optional[Review]:
        """Get review by user and book."""
        result = await self.session.execute(
            select(ReviewModel).where(
                and_(
                    ReviewModel.user_id == user_id,
                    ReviewModel.book_id == book_id,
                )
            )
        )
        db_review = result.scalar_one_or_none()
        return self._to_entity(db_review) if db_review else None

    async def update(self, review: Review) -> Review:
        """Update review."""
        result = await self.session.execute(select(ReviewModel).where(ReviewModel.id == review.id))
        db_review = result.scalar_one()

        db_review.rating = review.rating
        db_review.comment = review.comment

        await self.session.flush()
        return self._to_entity(db_review)

    async def delete(self, review_id: int) -> bool:
        """Delete review."""
        result = await self.session.execute(select(ReviewModel).where(ReviewModel.id == review_id))
        db_review = result.scalar_one_or_none()

        if db_review:
            await self.session.delete(db_review)
            await self.session.flush()
            return True
        return False

    @staticmethod
    def _to_entity(model: ReviewModel) -> Review:
        """Convert database model to domain entity."""
        return Review(
            id=model.id,
            user_id=model.user_id,
            book_id=model.book_id,
            rating=model.rating,
            comment=model.comment,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
