"""Book domain entity."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Book:
    """Book entity representing a library book with content."""

    id: Optional[int]
    title: str
    author: str
    isbn: Optional[str]
    description: Optional[str]
    file_path: str
    file_type: str
    summary: Optional[str]
    total_copies: int
    available_copies: int
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        """Validate book entity."""
        if not self.title:
            raise ValueError("Book title is required")
        if not self.author:
            raise ValueError("Book author is required")
        if self.total_copies < 0:
            raise ValueError("Total copies cannot be negative")
        if self.available_copies > self.total_copies:
            raise ValueError("Available copies cannot exceed total copies")

    def is_available(self) -> bool:
        """Check if book is available for borrowing."""
        return self.available_copies > 0


@dataclass
class BorrowRecord:
    """Borrow record entity."""

    id: Optional[int]
    user_id: int
    book_id: int
    borrowed_at: datetime
    due_date: datetime
    returned_at: Optional[datetime]
    is_active: bool

    def is_overdue(self) -> bool:
        """Check if the borrow record is overdue."""
        if self.returned_at:
            return False
        return datetime.utcnow() > self.due_date
