"""Unit tests for services."""

from datetime import datetime

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.auth_service import AuthService
from app.domain.entities.user import User
from app.infrastructure.repositories.user_preference_repository import (
    SQLAlchemyUserPreferenceRepository,
)
from app.infrastructure.repositories.user_repository import SQLAlchemyUserRepository


class TestAuthService:
    """Test authentication service."""

    @pytest.mark.asyncio
    async def test_register_user_success(self, db_session: AsyncSession) -> None:
        """Test successful user registration."""
        # Arrange
        user_repo = SQLAlchemyUserRepository(db_session)
        pref_repo = SQLAlchemyUserPreferenceRepository(db_session)
        auth_service = AuthService(user_repo, pref_repo)
        
        # Act
        user = await auth_service.register_user(
            email="test@example.com",
            username="testuser",
            password="password123",
            full_name="Test User",
        )
        
        # Assert
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.is_active is True
        assert user.hashed_password != "password123"  # Should be hashed

    @pytest.mark.asyncio
    async def test_register_duplicate_email_fails(self, db_session: AsyncSession) -> None:
        """Test that duplicate email registration fails."""
        # Arrange
        user_repo = SQLAlchemyUserRepository(db_session)
        pref_repo = SQLAlchemyUserPreferenceRepository(db_session)
        auth_service = AuthService(user_repo, pref_repo)
        
        await auth_service.register_user(
            email="test@example.com",
            username="user1",
            password="password123",
            full_name=None,
        )
        
        # Act & Assert
        with pytest.raises(Exception):  # Should raise HTTPException
            await auth_service.register_user(
                email="test@example.com",
                username="user2",
                password="password123",
                full_name=None,
            )

    @pytest.mark.asyncio
    async def test_authenticate_user_success(self, db_session: AsyncSession) -> None:
        """Test successful user authentication."""
        # Arrange
        user_repo = SQLAlchemyUserRepository(db_session)
        pref_repo = SQLAlchemyUserPreferenceRepository(db_session)
        auth_service = AuthService(user_repo, pref_repo)
        
        await auth_service.register_user(
            email="test@example.com",
            username="testuser",
            password="password123",
            full_name=None,
        )
        
        # Act
        user = await auth_service.authenticate_user(
            username="testuser",
            password="password123",
        )
        
        # Assert
        assert user.username == "testuser"
        assert user.is_active is True

    @pytest.mark.asyncio
    async def test_authenticate_wrong_password_fails(self, db_session: AsyncSession) -> None:
        """Test that wrong password fails authentication."""
        # Arrange
        user_repo = SQLAlchemyUserRepository(db_session)
        pref_repo = SQLAlchemyUserPreferenceRepository(db_session)
        auth_service = AuthService(user_repo, pref_repo)
        
        await auth_service.register_user(
            email="test@example.com",
            username="testuser",
            password="password123",
            full_name=None,
        )
        
        # Act & Assert
        with pytest.raises(Exception):  # Should raise HTTPException
            await auth_service.authenticate_user(
                username="testuser",
                password="wrongpassword",
            )

    @pytest.mark.asyncio
    async def test_create_token_contains_user_data(self, db_session: AsyncSession) -> None:
        """Test that JWT token contains correct user data."""
        # Arrange
        user_repo = SQLAlchemyUserRepository(db_session)
        pref_repo = SQLAlchemyUserPreferenceRepository(db_session)
        auth_service = AuthService(user_repo, pref_repo)
        
        user = User(
            id=123,
            email="test@example.com",
            username="testuser",
            hashed_password="hashed",
            full_name="Test",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        # Act
        token = auth_service.create_token(user)
        
        # Assert
        assert token is not None
        assert len(token) > 0
        # Token should contain user info (can decode to verify)
        from app.core.security import decode_access_token
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["sub"] == "123"
        assert payload["username"] == "testuser"
