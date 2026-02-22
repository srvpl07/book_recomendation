"""User preference repository implementation using SQLAlchemy."""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.review import UserPreference
from app.domain.interfaces.repositories import UserPreferenceRepository
from app.infrastructure.database.models import UserPreferenceModel


class SQLAlchemyUserPreferenceRepository(UserPreferenceRepository):
    """SQLAlchemy implementation of UserPreferenceRepository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.session = session

    async def create(self, preference: UserPreference) -> UserPreference:
        """Create user preference."""
        db_preference = UserPreferenceModel(
            user_id=preference.user_id,
            preferred_authors=preference.preferred_authors,
            preferred_genres=preference.preferred_genres,
            preferred_tags=preference.preferred_tags,
        )
        self.session.add(db_preference)
        await self.session.flush()
        return self._to_entity(db_preference)

    async def get_by_user(self, user_id: int) -> Optional[UserPreference]:
        """Get user preference by user ID."""
        result = await self.session.execute(
            select(UserPreferenceModel).where(UserPreferenceModel.user_id == user_id)
        )
        db_preference = result.scalar_one_or_none()
        return self._to_entity(db_preference) if db_preference else None

    async def update(self, preference: UserPreference) -> UserPreference:
        """Update user preference."""
        result = await self.session.execute(
            select(UserPreferenceModel).where(UserPreferenceModel.id == preference.id)
        )
        db_preference = result.scalar_one()

        db_preference.preferred_authors = preference.preferred_authors
        db_preference.preferred_genres = preference.preferred_genres
        db_preference.preferred_tags = preference.preferred_tags

        await self.session.flush()
        return self._to_entity(db_preference)

    @staticmethod
    def _to_entity(model: UserPreferenceModel) -> UserPreference:
        """Convert database model to domain entity."""
        return UserPreference(
            id=model.id,
            user_id=model.user_id,
            preferred_authors=model.preferred_authors or [],
            preferred_genres=model.preferred_genres or [],
            preferred_tags=model.preferred_tags or [],
            updated_at=model.updated_at,
        )
