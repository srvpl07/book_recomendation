"""Authentication service with business logic."""

from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, get_password_hash, verify_password
from app.domain.entities.review import UserPreference
from app.domain.entities.user import User
from app.domain.interfaces.repositories import UserPreferenceRepository, UserRepository


class AuthService:
    """Service for authentication and user management."""

    def __init__(
        self,
        user_repo: UserRepository,
        preference_repo: UserPreferenceRepository,
    ) -> None:
        """Initialize auth service with repositories."""
        self.user_repo = user_repo
        self.preference_repo = preference_repo

    async def register_user(self, email: str, username: str, password: str, full_name: Optional[str]) -> User:
        """Register a new user with validation."""
        # Check if user already exists
        existing_email = await self.user_repo.get_by_email(email)
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        existing_username = await self.user_repo.get_by_username(username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken",
            )

        # Create user entity
        user = User(
            id=None,
            email=email,
            username=username,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        # Save to database
        user = await self.user_repo.create(user)

        # Initialize user preferences for recommendation engine
        preference = UserPreference(
            id=None,
            user_id=user.id,  # type: ignore
            preferred_authors=[],
            preferred_genres=[],
            preferred_tags=[],
            updated_at=datetime.utcnow(),
        )
        await self.preference_repo.create(preference)

        return user

    async def authenticate_user(self, username: str, password: str) -> User:
        """Authenticate user and return user entity."""
        user = await self.user_repo.get_by_username(username)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )

        if not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        return user

    def create_token(self, user: User) -> str:
        """Create JWT access token for user."""
        token_data = {"sub": str(user.id), "username": user.username}
        return create_access_token(token_data)

    async def get_user_by_id(self, user_id: int) -> User:
        """Get user by ID with validation."""
        user = await self.user_repo.get_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        return user

    async def update_user(self, user_id: int, email: Optional[str], full_name: Optional[str]) -> User:
        """Update user information."""
        user = await self.get_user_by_id(user_id)

        if email and email != user.email:
            existing = await self.user_repo.get_by_email(email)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already in use",
                )
            user.email = email

        if full_name is not None:
            user.full_name = full_name

        user.updated_at = datetime.utcnow()
        return await self.user_repo.update(user)
