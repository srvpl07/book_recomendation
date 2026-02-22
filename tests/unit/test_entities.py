"""Tests for domain entities."""

from datetime import datetime, timedelta

import pytest

from app.domain.entities.book import Book, BorrowRecord
from app.domain.entities.review import Review, UserPreference
from app.domain.entities.user import User


class TestUserEntity:
    """Test User entity validation."""

    def test_valid_user_creation(self) -> None:
        """Test creating valid user."""
        user = User(
            id=1,
            email="test@example.com",
            username="testuser",
            hashed_password="hashedpass",
            full_name="Test User",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        assert user.email == "test@example.com"
        assert user.username == "testuser"

    def test_invalid_email_raises_error(self) -> None:
        """Test that invalid email raises error."""
        with pytest.raises(ValueError, match="Invalid email"):
            User(
                id=1,
                email="invalid-email",
                username="testuser",
                hashed_password="hashedpass",
                full_name=None,
                is_active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

    def test_short_username_raises_error(self) -> None:
        """Test that short username raises error."""
        with pytest.raises(ValueError, match="at least 3 characters"):
            User(
                id=1,
                email="test@example.com",
                username="ab",
                hashed_password="hashedpass",
                full_name=None,
                is_active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )


class TestBookEntity:
    """Test Book entity validation."""

    def test_valid_book_creation(self) -> None:
        """Test creating valid book."""
        book = Book(
            id=1,
            title="Test Book",
            author="Test Author",
            isbn="1234567890",
            description="A test book",
            file_path="/path/to/book.txt",
            file_type="txt",
            summary=None,
            total_copies=5,
            available_copies=3,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        assert book.title == "Test Book"
        assert book.total_copies == 5

    def test_book_is_available(self) -> None:
        """Test book availability check."""
        book = Book(
            id=1,
            title="Available Book",
            author="Author",
            isbn=None,
            description=None,
            file_path="/path",
            file_type="txt",
            summary=None,
            total_copies=5,
            available_copies=3,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        assert book.is_available() is True
        
        # Make unavailable
        book.available_copies = 0
        assert book.is_available() is False

    def test_negative_copies_raises_error(self) -> None:
        """Test that negative copies raises error."""
        with pytest.raises(ValueError, match="cannot be negative"):
            Book(
                id=1,
                title="Book",
                author="Author",
                isbn=None,
                description=None,
                file_path="/path",
                file_type="txt",
                summary=None,
                total_copies=-1,
                available_copies=0,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

    def test_available_exceeds_total_raises_error(self) -> None:
        """Test that available > total raises error."""
        with pytest.raises(ValueError, match="cannot exceed total"):
            Book(
                id=1,
                title="Book",
                author="Author",
                isbn=None,
                description=None,
                file_path="/path",
                file_type="txt",
                summary=None,
                total_copies=5,
                available_copies=10,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )


class TestBorrowRecordEntity:
    """Test BorrowRecord entity."""

    def test_borrow_is_overdue(self) -> None:
        """Test overdue detection."""
        # Not overdue - future due date
        record = BorrowRecord(
            id=1,
            user_id=1,
            book_id=1,
            borrowed_at=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=7),
            returned_at=None,
            is_active=True,
        )
        
        assert record.is_overdue() is False
        
        # Overdue - past due date
        record.due_date = datetime.utcnow() - timedelta(days=1)
        assert record.is_overdue() is True
        
        # Not overdue - already returned
        record.returned_at = datetime.utcnow()
        assert record.is_overdue() is False


class TestReviewEntity:
    """Test Review entity validation."""

    def test_valid_review_creation(self) -> None:
        """Test creating valid review."""
        review = Review(
            id=1,
            user_id=1,
            book_id=1,
            rating=4,
            comment="Good book!",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        assert review.rating == 4
        assert review.comment == "Good book!"

    def test_rating_below_1_raises_error(self) -> None:
        """Test that rating < 1 raises error."""
        with pytest.raises(ValueError, match="between 1 and 5"):
            Review(
                id=1,
                user_id=1,
                book_id=1,
                rating=0,
                comment=None,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

    def test_rating_above_5_raises_error(self) -> None:
        """Test that rating > 5 raises error."""
        with pytest.raises(ValueError, match="between 1 and 5"):
            Review(
                id=1,
                user_id=1,
                book_id=1,
                rating=6,
                comment=None,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )


class TestUserPreferenceEntity:
    """Test UserPreference entity."""

    def test_add_author(self) -> None:
        """Test adding author to preferences."""
        pref = UserPreference(
            id=1,
            user_id=1,
            preferred_authors=[],
            preferred_genres=[],
            preferred_tags=[],
            updated_at=datetime.utcnow(),
        )
        
        pref.add_author("John Doe")
        assert "John Doe" in pref.preferred_authors
        
        # Should not add duplicate
        pref.add_author("John Doe")
        assert pref.preferred_authors.count("John Doe") == 1

    def test_add_genre(self) -> None:
        """Test adding genre to preferences."""
        pref = UserPreference(
            id=1,
            user_id=1,
            preferred_authors=[],
            preferred_genres=[],
            preferred_tags=[],
            updated_at=datetime.utcnow(),
        )
        
        pref.add_genre("Mystery")
        assert "Mystery" in pref.preferred_genres
        
        # Should not add duplicate
        pref.add_genre("Mystery")
        assert pref.preferred_genres.count("Mystery") == 1
