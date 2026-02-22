"""Book service with business logic for book management."""

from __future__ import annotations

import io
from datetime import datetime, timedelta
from typing import BinaryIO, Optional

from fastapi import HTTPException, status, UploadFile

from app.domain.entities.book import Book, BorrowRecord
from app.domain.interfaces.llm import LLMProvider
from app.domain.interfaces.repositories import BookRepository, BorrowRepository
from app.domain.interfaces.storage import StorageProvider


class BookService:
    """Service for book management and operations."""

    def __init__(
        self,
        book_repo: BookRepository,
        borrow_repo: BorrowRepository,
        storage: StorageProvider,
        llm: LLMProvider,
    ) -> None:
        """Initialize book service with dependencies."""
        self.book_repo = book_repo
        self.borrow_repo = borrow_repo
        self.storage = storage
        self.llm = llm

    async def create_book(
        self,
        title: str,
        author: str,
        file: UploadFile,
        isbn: Optional[str] = None,
        description: Optional[str] = None,
        total_copies: int = 1,
    ) -> Book:
        """Create a new book with file upload."""
        # Generate unique file path
        file_extension = file.filename.split(".")[-1] if file.filename else "txt"
        file_path = f"books/{datetime.utcnow().timestamp()}_{title.replace(' ', '_')}.{file_extension}"

        # Upload file to storage
        file_content = await file.read()
        await self.storage.upload_file(io.BytesIO(file_content), file_path)

        # Create book entity
        book = Book(
            id=None,
            title=title,
            author=author,
            isbn=isbn,
            description=description,
            file_path=file_path,
            file_type=file_extension,
            summary=None,
            total_copies=total_copies,
            available_copies=total_copies,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        # Save to database
        book = await self.book_repo.create(book)

        # Trigger async summarization (imported here to avoid circular dependency)
        from app.application.tasks.llm_tasks import generate_book_summary
        generate_book_summary.delay(book.id, file_content.decode("utf-8", errors="ignore"))  # type: ignore

        return book

    async def get_book(self, book_id: int) -> Book:
        """Get book by ID with validation."""
        book = await self.book_repo.get_by_id(book_id)
        
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found",
            )

        return book

    async def list_books(self, skip: int = 0, limit: int = 100) -> list[Book]:
        """List all books with pagination."""
        return await self.book_repo.list_all(skip, limit)

    async def update_book(
        self,
        book_id: int,
        title: Optional[str] = None,
        author: Optional[str] = None,
        isbn: Optional[str] = None,
        description: Optional[str] = None,
        total_copies: Optional[int] = None,
    ) -> Book:
        """Update book metadata."""
        book = await self.get_book(book_id)

        if title:
            book.title = title
        if author:
            book.author = author
        if isbn is not None:
            book.isbn = isbn
        if description is not None:
            book.description = description
        if total_copies is not None:
            # Adjust available copies proportionally
            diff = total_copies - book.total_copies
            book.total_copies = total_copies
            book.available_copies = max(0, book.available_copies + diff)

        book.updated_at = datetime.utcnow()
        return await self.book_repo.update(book)

    async def delete_book(self, book_id: int) -> bool:
        """Delete book and its file."""
        book = await self.get_book(book_id)

        # Delete file from storage
        await self.storage.delete_file(book.file_path)

        # Delete from database
        return await self.book_repo.delete(book_id)

    async def borrow_book(self, user_id: int, book_id: int) -> BorrowRecord:
        """Borrow a book for a user."""
        book = await self.get_book(book_id)

        # Check if book is available
        if not book.is_available():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Book is not available for borrowing",
            )

        # Check if user already has an active borrow
        active_borrow = await self.borrow_repo.get_active_by_user_and_book(user_id, book_id)
        if active_borrow:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have already borrowed this book",
            )

        # Create borrow record (14 days loan period)
        borrow_record = BorrowRecord(
            id=None,
            user_id=user_id,
            book_id=book_id,
            borrowed_at=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=14),
            returned_at=None,
            is_active=True,
        )

        borrow_record = await self.borrow_repo.create(borrow_record)

        # Update book availability
        book.available_copies -= 1
        await self.book_repo.update(book)

        return borrow_record

    async def return_book(self, user_id: int, book_id: int) -> BorrowRecord:
        """Return a borrowed book."""
        # Get active borrow record
        borrow_record = await self.borrow_repo.get_active_by_user_and_book(user_id, book_id)
        
        if not borrow_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No active borrow record found",
            )

        # Update borrow record
        borrow_record.returned_at = datetime.utcnow()
        borrow_record.is_active = False
        borrow_record = await self.borrow_repo.update(borrow_record)

        # Update book availability
        book = await self.get_book(book_id)
        book.available_copies += 1
        await self.book_repo.update(book)

        return borrow_record

    async def search_books(self, query: str) -> list[Book]:
        """Search books by title or author."""
        return await self.book_repo.search(query)
