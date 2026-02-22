"""Repository interfaces for data access abstraction."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.book import Book, BorrowRecord
from app.domain.entities.review import Review, UserPreference
from app.domain.entities.user import User


class UserRepository(ABC):
    """Abstract repository for User entity."""

    @abstractmethod
    async def create(self, user: User) -> User:
        """Create a new user."""
        pass

    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        pass

    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        pass

    @abstractmethod
    async def update(self, user: User) -> User:
        """Update user."""
        pass

    @abstractmethod
    async def delete(self, user_id: int) -> bool:
        """Delete user."""
        pass


class BookRepository(ABC):
    """Abstract repository for Book entity."""

    @abstractmethod
    async def create(self, book: Book) -> Book:
        """Create a new book."""
        pass

    @abstractmethod
    async def get_by_id(self, book_id: int) -> Optional[Book]:
        """Get book by ID."""
        pass

    @abstractmethod
    async def list_all(self, skip: int = 0, limit: int = 100) -> list[Book]:
        """List all books with pagination."""
        pass

    @abstractmethod
    async def update(self, book: Book) -> Book:
        """Update book."""
        pass

    @abstractmethod
    async def delete(self, book_id: int) -> bool:
        """Delete book."""
        pass

    @abstractmethod
    async def search(self, query: str) -> list[Book]:
        """Search books by title or author."""
        pass


class BorrowRepository(ABC):
    """Abstract repository for BorrowRecord entity."""

    @abstractmethod
    async def create(self, record: BorrowRecord) -> BorrowRecord:
        """Create a new borrow record."""
        pass

    @abstractmethod
    async def get_active_by_user_and_book(
        self, user_id: int, book_id: int
    ) -> Optional[BorrowRecord]:
        """Get active borrow record for user and book."""
        pass

    @abstractmethod
    async def get_user_borrows(self, user_id: int) -> list[BorrowRecord]:
        """Get all borrow records for a user."""
        pass

    @abstractmethod
    async def update(self, record: BorrowRecord) -> BorrowRecord:
        """Update borrow record."""
        pass

    @abstractmethod
    async def has_borrowed(self, user_id: int, book_id: int) -> bool:
        """Check if user has ever borrowed a book."""
        pass


class ReviewRepository(ABC):
    """Abstract repository for Review entity."""

    @abstractmethod
    async def create(self, review: Review) -> Review:
        """Create a new review."""
        pass

    @abstractmethod
    async def get_by_id(self, review_id: int) -> Optional[Review]:
        """Get review by ID."""
        pass

    @abstractmethod
    async def get_by_book(self, book_id: int) -> list[Review]:
        """Get all reviews for a book."""
        pass

    @abstractmethod
    async def get_by_user_and_book(self, user_id: int, book_id: int) -> Optional[Review]:
        """Get review by user and book."""
        pass

    @abstractmethod
    async def update(self, review: Review) -> Review:
        """Update review."""
        pass

    @abstractmethod
    async def delete(self, review_id: int) -> bool:
        """Delete review."""
        pass


class UserPreferenceRepository(ABC):
    """Abstract repository for UserPreference entity."""

    @abstractmethod
    async def create(self, preference: UserPreference) -> UserPreference:
        """Create user preference."""
        pass

    @abstractmethod
    async def get_by_user(self, user_id: int) -> Optional[UserPreference]:
        """Get user preference by user ID."""
        pass

    @abstractmethod
    async def update(self, preference: UserPreference) -> UserPreference:
        """Update user preference."""
        pass
