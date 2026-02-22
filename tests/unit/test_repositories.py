"""Tests for repository implementations."""

from datetime import datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.book import Book, BorrowRecord
from app.domain.entities.review import Review
from app.domain.entities.user import User
from app.infrastructure.repositories.book_repository import SQLAlchemyBookRepository
from app.infrastructure.repositories.borrow_repository import SQLAlchemyBorrowRepository
from app.infrastructure.repositories.review_repository import SQLAlchemyReviewRepository
from app.infrastructure.repositories.user_repository import SQLAlchemyUserRepository


class TestUserRepository:
    """Test user repository operations."""

    @pytest.mark.asyncio
    async def test_create_user(self, db_session: AsyncSession) -> None:
        """Test creating a user."""
        repo = SQLAlchemyUserRepository(db_session)
        
        user = User(
            id=None,
            email="test@example.com",
            username="testuser",
            hashed_password="hashedpass",
            full_name="Test User",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        created_user = await repo.create(user)
        
        assert created_user.id is not None
        assert created_user.email == "test@example.com"
        assert created_user.username == "testuser"

    @pytest.mark.asyncio
    async def test_get_user_by_email(self, db_session: AsyncSession) -> None:
        """Test retrieving user by email."""
        repo = SQLAlchemyUserRepository(db_session)
        
        user = User(
            id=None,
            email="unique@example.com",
            username="uniqueuser",
            hashed_password="hashedpass",
            full_name=None,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        await repo.create(user)
        found_user = await repo.get_by_email("unique@example.com")
        
        assert found_user is not None
        assert found_user.email == "unique@example.com"

    @pytest.mark.asyncio
    async def test_get_user_by_username(self, db_session: AsyncSession) -> None:
        """Test retrieving user by username."""
        repo = SQLAlchemyUserRepository(db_session)
        
        user = User(
            id=None,
            email="test2@example.com",
            username="testuser2",
            hashed_password="hashedpass",
            full_name=None,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        await repo.create(user)
        found_user = await repo.get_by_username("testuser2")
        
        assert found_user is not None
        assert found_user.username == "testuser2"


class TestBookRepository:
    """Test book repository operations."""

    @pytest.mark.asyncio
    async def test_create_book(self, db_session: AsyncSession) -> None:
        """Test creating a book."""
        repo = SQLAlchemyBookRepository(db_session)
        
        book = Book(
            id=None,
            title="Test Book",
            author="Test Author",
            isbn="1234567890",
            description="A test book",
            file_path="/path/to/book.txt",
            file_type="txt",
            summary=None,
            total_copies=5,
            available_copies=5,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        created_book = await repo.create(book)
        
        assert created_book.id is not None
        assert created_book.title == "Test Book"
        assert created_book.available_copies == 5

    @pytest.mark.asyncio
    async def test_list_books(self, db_session: AsyncSession) -> None:
        """Test listing books with pagination."""
        repo = SQLAlchemyBookRepository(db_session)
        
        # Create multiple books
        for i in range(3):
            book = Book(
                id=None,
                title=f"Book {i}",
                author=f"Author {i}",
                isbn=None,
                description=None,
                file_path=f"/path/book{i}.txt",
                file_type="txt",
                summary=None,
                total_copies=1,
                available_copies=1,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            await repo.create(book)
        
        books = await repo.list_all(skip=0, limit=10)
        
        assert len(books) == 3

    @pytest.mark.asyncio
    async def test_search_books(self, db_session: AsyncSession) -> None:
        """Test searching books by title/author."""
        repo = SQLAlchemyBookRepository(db_session)
        
        book = Book(
            id=None,
            title="Python Programming",
            author="John Doe",
            isbn=None,
            description=None,
            file_path="/path/python.txt",
            file_type="txt",
            summary=None,
            total_copies=1,
            available_copies=1,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        await repo.create(book)
        
        results = await repo.search("Python")
        
        assert len(results) == 1
        assert results[0].title == "Python Programming"


class TestBorrowRepository:
    """Test borrow repository operations."""

    @pytest.mark.asyncio
    async def test_create_borrow_record(self, db_session: AsyncSession) -> None:
        """Test creating a borrow record."""
        # Create user and book first
        user_repo = SQLAlchemyUserRepository(db_session)
        book_repo = SQLAlchemyBookRepository(db_session)
        borrow_repo = SQLAlchemyBorrowRepository(db_session)
        
        user = await user_repo.create(User(
            id=None,
            email="borrower@example.com",
            username="borrower",
            hashed_password="pass",
            full_name=None,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        ))
        
        book = await book_repo.create(Book(
            id=None,
            title="Borrowable Book",
            author="Author",
            isbn=None,
            description=None,
            file_path="/path/book.txt",
            file_type="txt",
            summary=None,
            total_copies=1,
            available_copies=1,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        ))
        
        borrow = BorrowRecord(
            id=None,
            user_id=user.id,  # type: ignore
            book_id=book.id,  # type: ignore
            borrowed_at=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=14),
            returned_at=None,
            is_active=True,
        )
        
        created_borrow = await borrow_repo.create(borrow)
        
        assert created_borrow.id is not None
        assert created_borrow.is_active is True

    @pytest.mark.asyncio
    async def test_has_borrowed(self, db_session: AsyncSession) -> None:
        """Test checking if user has borrowed a book."""
        user_repo = SQLAlchemyUserRepository(db_session)
        book_repo = SQLAlchemyBookRepository(db_session)
        borrow_repo = SQLAlchemyBorrowRepository(db_session)
        
        user = await user_repo.create(User(
            id=None,
            email="user@example.com",
            username="user1",
            hashed_password="pass",
            full_name=None,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        ))
        
        book = await book_repo.create(Book(
            id=None,
            title="Book",
            author="Author",
            isbn=None,
            description=None,
            file_path="/path/book.txt",
            file_type="txt",
            summary=None,
            total_copies=1,
            available_copies=1,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        ))
        
        # Initially false
        has_borrowed = await borrow_repo.has_borrowed(user.id, book.id)  # type: ignore
        assert has_borrowed is False
        
        # Create borrow record
        borrow = BorrowRecord(
            id=None,
            user_id=user.id,  # type: ignore
            book_id=book.id,  # type: ignore
            borrowed_at=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=14),
            returned_at=None,
            is_active=True,
        )
        await borrow_repo.create(borrow)
        
        # Now true
        has_borrowed = await borrow_repo.has_borrowed(user.id, book.id)  # type: ignore
        assert has_borrowed is True


class TestReviewRepository:
    """Test review repository operations."""

    @pytest.mark.asyncio
    async def test_create_review(self, db_session: AsyncSession) -> None:
        """Test creating a review."""
        user_repo = SQLAlchemyUserRepository(db_session)
        book_repo = SQLAlchemyBookRepository(db_session)
        review_repo = SQLAlchemyReviewRepository(db_session)
        
        user = await user_repo.create(User(
            id=None,
            email="reviewer@example.com",
            username="reviewer",
            hashed_password="pass",
            full_name=None,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        ))
        
        book = await book_repo.create(Book(
            id=None,
            title="Reviewable Book",
            author="Author",
            isbn=None,
            description=None,
            file_path="/path/book.txt",
            file_type="txt",
            summary=None,
            total_copies=1,
            available_copies=1,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        ))
        
        review = Review(
            id=None,
            user_id=user.id,  # type: ignore
            book_id=book.id,  # type: ignore
            rating=5,
            comment="Great book!",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        created_review = await review_repo.create(review)
        
        assert created_review.id is not None
        assert created_review.rating == 5
        assert created_review.comment == "Great book!"

    @pytest.mark.asyncio
    async def test_get_reviews_by_book(self, db_session: AsyncSession) -> None:
        """Test getting all reviews for a book."""
        user_repo = SQLAlchemyUserRepository(db_session)
        book_repo = SQLAlchemyBookRepository(db_session)
        review_repo = SQLAlchemyReviewRepository(db_session)
        
        user = await user_repo.create(User(
            id=None,
            email="user@example.com",
            username="user",
            hashed_password="pass",
            full_name=None,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        ))
        
        book = await book_repo.create(Book(
            id=None,
            title="Book",
            author="Author",
            isbn=None,
            description=None,
            file_path="/path/book.txt",
            file_type="txt",
            summary=None,
            total_copies=1,
            available_copies=1,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        ))
        
        # Create multiple reviews
        for rating in [3, 4, 5]:
            review = Review(
                id=None,
                user_id=user.id,  # type: ignore
                book_id=book.id,  # type: ignore
                rating=rating,
                comment=f"Rating {rating}",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            await review_repo.create(review)
        
        reviews = await review_repo.get_by_book(book.id)  # type: ignore
        
        assert len(reviews) == 3
