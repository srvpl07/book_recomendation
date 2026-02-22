"""Book repository implementation using SQLAlchemy."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.book import Book
from app.domain.interfaces.repositories import BookRepository
from app.infrastructure.database.models import BookModel


class SQLAlchemyBookRepository(BookRepository):
    """SQLAlchemy implementation of BookRepository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.session = session

    async def create(self, book: Book) -> Book:
        """Create a new book in database."""
        db_book = BookModel(
            title=book.title,
            author=book.author,
            isbn=book.isbn,
            description=book.description,
            file_path=book.file_path,
            file_type=book.file_type,
            summary=book.summary,
            total_copies=book.total_copies,
            available_copies=book.available_copies,
        )
        self.session.add(db_book)
        await self.session.flush()
        return self._to_entity(db_book)

    async def get_by_id(self, book_id: int) -> Optional[Book]:
        """Get book by ID."""
        result = await self.session.execute(select(BookModel).where(BookModel.id == book_id))
        db_book = result.scalar_one_or_none()
        return self._to_entity(db_book) if db_book else None

    async def list_all(self, skip: int = 0, limit: int = 100) -> list[Book]:
        """List all books with pagination."""
        result = await self.session.execute(
            select(BookModel).offset(skip).limit(limit).order_by(BookModel.created_at.desc())
        )
        db_books = result.scalars().all()
        return [self._to_entity(db_book) for db_book in db_books]

    async def update(self, book: Book) -> Book:
        """Update existing book."""
        result = await self.session.execute(select(BookModel).where(BookModel.id == book.id))
        db_book = result.scalar_one()

        db_book.title = book.title
        db_book.author = book.author
        db_book.isbn = book.isbn
        db_book.description = book.description
        db_book.summary = book.summary
        db_book.total_copies = book.total_copies
        db_book.available_copies = book.available_copies

        await self.session.flush()
        return self._to_entity(db_book)

    async def delete(self, book_id: int) -> bool:
        """Delete book by ID."""
        result = await self.session.execute(select(BookModel).where(BookModel.id == book_id))
        db_book = result.scalar_one_or_none()

        if db_book:
            await self.session.delete(db_book)
            await self.session.flush()
            return True
        return False

    async def search(self, query: str) -> list[Book]:
        """Search books by title or author."""
        search_pattern = f"%{query}%"
        result = await self.session.execute(
            select(BookModel).where(
                or_(
                    BookModel.title.ilike(search_pattern),
                    BookModel.author.ilike(search_pattern),
                )
            )
        )
        db_books = result.scalars().all()
        return [self._to_entity(db_book) for db_book in db_books]

    @staticmethod
    def _to_entity(model: BookModel) -> Book:
        """Convert database model to domain entity."""
        return Book(
            id=model.id,
            title=model.title,
            author=model.author,
            isbn=model.isbn,
            description=model.description,
            file_path=model.file_path,
            file_type=model.file_type,
            summary=model.summary,
            total_copies=model.total_copies,
            available_copies=model.available_copies,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
