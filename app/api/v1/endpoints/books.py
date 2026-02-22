"""Book management API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.api.v1.dependencies import get_book_service, get_current_user_id
from app.application.schemas.book import BookResponse, BorrowResponse
from app.application.services.book_service import BookService

router = APIRouter()


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    title: str = Form(...),
    author: str = Form(...),
    file: UploadFile = File(...),
    isbn: str = Form(None),
    description: str = Form(None),
    total_copies: int = Form(1),
    user_id: int = Depends(get_current_user_id),
    book_service: BookService = Depends(get_book_service),
) -> BookResponse:
    """
    Upload a new book with file content.
    
    - **title**: Book title (required)
    - **author**: Book author (required)
    - **file**: Book file (text/PDF) (required)
    - **isbn**: ISBN number (optional)
    - **description**: Book description (optional)
    - **total_copies**: Number of copies (default: 1)
    
    This endpoint accepts multipart/form-data and uploads the actual book file.
    A background task will generate a summary using LLM.
    """
    book = await book_service.create_book(
        title=title,
        author=author,
        file=file,
        isbn=isbn,
        description=description,
        total_copies=total_copies,
    )
    
    return BookResponse.model_validate(book)


@router.get("", response_model=List[BookResponse])
async def list_books(
    skip: int = 0,
    limit: int = 100,
    book_service: BookService = Depends(get_book_service),
) -> List[BookResponse]:
    """
    List all books with pagination.
    
    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum number of records to return (default: 100)
    """
    books = await book_service.list_books(skip=skip, limit=limit)
    return [BookResponse.model_validate(book) for book in books]


@router.get("/search", response_model=List[BookResponse])
async def search_books(
    q: str,
    book_service: BookService = Depends(get_book_service),
) -> List[BookResponse]:
    """
    Search books by title or author.
    
    - **q**: Search query
    """
    books = await book_service.search_books(query=q)
    return [BookResponse.model_validate(book) for book in books]


@router.get("/{book_id}", response_model=BookResponse)
async def get_book(
    book_id: int,
    book_service: BookService = Depends(get_book_service),
) -> BookResponse:
    """Get book details by ID."""
    book = await book_service.get_book(book_id)
    return BookResponse.model_validate(book)


@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    title: str = Form(None),
    author: str = Form(None),
    isbn: str = Form(None),
    description: str = Form(None),
    total_copies: int = Form(None),
    user_id: int = Depends(get_current_user_id),
    book_service: BookService = Depends(get_book_service),
) -> BookResponse:
    """
    Update book metadata.
    
    - **title**: New title (optional)
    - **author**: New author (optional)
    - **isbn**: New ISBN (optional)
    - **description**: New description (optional)
    - **total_copies**: New total copies (optional)
    """
    book = await book_service.update_book(
        book_id=book_id,
        title=title,
        author=author,
        isbn=isbn,
        description=description,
        total_copies=total_copies,
    )
    
    return BookResponse.model_validate(book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    user_id: int = Depends(get_current_user_id),
    book_service: BookService = Depends(get_book_service),
) -> None:
    """Delete a book and its associated file."""
    await book_service.delete_book(book_id)


@router.post("/{book_id}/borrow", response_model=BorrowResponse)
async def borrow_book(
    book_id: int,
    user_id: int = Depends(get_current_user_id),
    book_service: BookService = Depends(get_book_service),
) -> BorrowResponse:
    """
    Borrow a book (14-day loan period).
    
    - User can only borrow available books
    - Cannot borrow if already have an active loan
    """
    borrow_record = await book_service.borrow_book(user_id=user_id, book_id=book_id)
    return BorrowResponse.model_validate(borrow_record)


@router.post("/{book_id}/return", response_model=BorrowResponse)
async def return_book(
    book_id: int,
    user_id: int = Depends(get_current_user_id),
    book_service: BookService = Depends(get_book_service),
) -> BorrowResponse:
    """Return a borrowed book."""
    borrow_record = await book_service.return_book(user_id=user_id, book_id=book_id)
    return BorrowResponse.model_validate(borrow_record)
