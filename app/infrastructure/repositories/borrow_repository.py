"""Borrow repository implementation using SQLAlchemy."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.book import BorrowRecord
from app.domain.interfaces.repositories import BorrowRepository
from app.infrastructure.database.models import BorrowRecordModel


class SQLAlchemyBorrowRepository(BorrowRepository):
    """SQLAlchemy implementation of BorrowRepository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.session = session

    async def create(self, record: BorrowRecord) -> BorrowRecord:
        """Create a new borrow record."""
        db_record = BorrowRecordModel(
            user_id=record.user_id,
            book_id=record.book_id,
            borrowed_at=record.borrowed_at,
            due_date=record.due_date,
            returned_at=record.returned_at,
            is_active=record.is_active,
        )
        self.session.add(db_record)
        await self.session.flush()
        return self._to_entity(db_record)

    async def get_active_by_user_and_book(
        self, user_id: int, book_id: int
    ) -> Optional[BorrowRecord]:
        """Get active borrow record for user and book."""
        result = await self.session.execute(
            select(BorrowRecordModel).where(
                and_(
                    BorrowRecordModel.user_id == user_id,
                    BorrowRecordModel.book_id == book_id,
                    BorrowRecordModel.is_active == True,
                )
            )
        )
        db_record = result.scalar_one_or_none()
        return self._to_entity(db_record) if db_record else None

    async def get_user_borrows(self, user_id: int) -> list[BorrowRecord]:
        """Get all borrow records for a user."""
        result = await self.session.execute(
            select(BorrowRecordModel)
            .where(BorrowRecordModel.user_id == user_id)
            .order_by(BorrowRecordModel.borrowed_at.desc())
        )
        db_records = result.scalars().all()
        return [self._to_entity(db_record) for db_record in db_records]

    async def update(self, record: BorrowRecord) -> BorrowRecord:
        """Update borrow record."""
        result = await self.session.execute(
            select(BorrowRecordModel).where(BorrowRecordModel.id == record.id)
        )
        db_record = result.scalar_one()

        db_record.returned_at = record.returned_at
        db_record.is_active = record.is_active

        await self.session.flush()
        return self._to_entity(db_record)

    async def has_borrowed(self, user_id: int, book_id: int) -> bool:
        """Check if user has ever borrowed a book."""
        result = await self.session.execute(
            select(BorrowRecordModel).where(
                and_(
                    BorrowRecordModel.user_id == user_id,
                    BorrowRecordModel.book_id == book_id,
                )
            )
        )
        return result.scalar_one_or_none() is not None

    @staticmethod
    def _to_entity(model: BorrowRecordModel) -> BorrowRecord:
        """Convert database model to domain entity."""
        return BorrowRecord(
            id=model.id,
            user_id=model.user_id,
            book_id=model.book_id,
            borrowed_at=model.borrowed_at,
            due_date=model.due_date,
            returned_at=model.returned_at,
            is_active=model.is_active,
        )
