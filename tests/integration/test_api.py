"""Integration tests for API endpoints."""

import io
from datetime import datetime

import pytest
from fastapi import status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.domain.entities.user import User
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.user_repository import SQLAlchemyUserRepository
from app.main import app


@pytest.fixture
async def test_client(db_session: AsyncSession) -> AsyncClient:
    """Create test HTTP client with database dependency override."""
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture
async def auth_token(db_session: AsyncSession) -> str:
    """Create authenticated user and return token."""
    user_repo = SQLAlchemyUserRepository(db_session)
    
    user = User(
        id=None,
        email="testuser@example.com",
        username="testuser",
        hashed_password="hashed",
        full_name="Test User",
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    
    created_user = await user_repo.create(user)
    
    # Create token
    token = create_access_token({"sub": str(created_user.id), "username": created_user.username})
    return token


class TestAuthEndpoints:
    """Test authentication endpoints."""

    @pytest.mark.asyncio
    async def test_root_endpoint(self, test_client: AsyncClient) -> None:
        """Test root endpoint returns API info."""
        response = await test_client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "message" in data
        assert "LuminaLib" in data["message"]

    @pytest.mark.asyncio
    async def test_health_check(self, test_client: AsyncClient) -> None:
        """Test health check endpoint."""
        response = await test_client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"


class TestProtectedEndpoints:
    """Test protected endpoints require authentication."""

    @pytest.mark.asyncio
    async def test_books_without_auth_fails(self, test_client: AsyncClient) -> None:
        """Test that listing books works without auth (public endpoint)."""
        response = await test_client.get("/books")
        
        # Books listing is public, should return 200 with empty list
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0  # No books in test database

    @pytest.mark.asyncio
    async def test_recommendations_without_auth_fails(self, test_client: AsyncClient) -> None:
        """Test that accessing recommendations without auth fails."""
        response = await test_client.get("/recommendations")
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
