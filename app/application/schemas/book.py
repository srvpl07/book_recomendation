"""Book related Pydantic schemas for API validation."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class BookBase(BaseModel):
    """Base book schema."""

    title: str = Field(..., max_length=500)
    author: str = Field(..., max_length=255)
    isbn: Optional[str] = Field(None, max_length=13)
    description: Optional[str] = None
    total_copies: int = Field(default=1, ge=1)


class BookCreate(BookBase):
    """Schema for book creation (metadata only, file uploaded separately)."""

    pass


class BookUpdate(BaseModel):
    """Schema for book update."""

    title: Optional[str] = Field(None, max_length=500)
    author: Optional[str] = Field(None, max_length=255)
    isbn: Optional[str] = Field(None, max_length=13)
    description: Optional[str] = None
    total_copies: Optional[int] = Field(None, ge=1)


class BookResponse(BookBase):
    """Schema for book response."""

    id: int
    file_path: str
    file_type: str
    summary: Optional[str] = None
    available_copies: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BorrowResponse(BaseModel):
    """Schema for borrow operation response."""

    id: int
    user_id: int
    book_id: int
    borrowed_at: datetime
    due_date: datetime
    returned_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True
