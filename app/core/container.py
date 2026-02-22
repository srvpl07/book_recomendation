"""Dependency Injection Container - SOLID Principles Implementation."""

from typing import Optional, Type

from app.application.services.auth_service import AuthService
from app.application.services.book_service import BookService
from app.application.services.recommendation_service import RecommendationService
from app.application.services.review_service import ReviewService
from app.core.config import settings
from app.domain.interfaces.llm import LLMProvider
from app.domain.interfaces.repositories import (
    BorrowRepository,
    ReviewRepository,
    UserPreferenceRepository,
    UserRepository,
)
from app.domain.interfaces.repositories import BookRepository as IBookRepository
from app.domain.interfaces.storage import StorageProvider
from app.infrastructure.llm.mock_provider import MockLLMProvider
from app.infrastructure.llm.ollama_provider import OllamaLLMProvider
from app.infrastructure.repositories.book_repository import SQLAlchemyBookRepository
from app.infrastructure.repositories.borrow_repository import SQLAlchemyBorrowRepository
from app.infrastructure.repositories.review_repository import SQLAlchemyReviewRepository
from app.infrastructure.repositories.user_preference_repository import (
    SQLAlchemyUserPreferenceRepository,
)
from app.infrastructure.repositories.user_repository import SQLAlchemyUserRepository
from app.infrastructure.storage.local_storage import LocalStorageProvider
from app.infrastructure.storage.minio_storage import MinIOStorageProvider


class Container:
    """
    Dependency Injection Container.
    
    This container implements the Factory pattern and provides
    swappable implementations based on configuration.
    """

    _storage_provider: Optional[StorageProvider] = None
    _llm_provider: Optional[LLMProvider] = None

    @classmethod
    def get_storage_provider(cls) -> StorageProvider:
        """
        Get storage provider based on STORAGE_BACKEND configuration.
        
        Supports: minio, local
        Swap by changing .env: STORAGE_BACKEND=local
        
        Returns:
            StorageProvider: Configured storage implementation
        """
        if cls._storage_provider is None:
            if settings.storage_backend == "minio":
                cls._storage_provider = MinIOStorageProvider()
            else:
                cls._storage_provider = LocalStorageProvider()
        return cls._storage_provider

    @classmethod
    def get_llm_provider(cls) -> LLMProvider:
        """
        Get LLM provider based on LLM_PROVIDER configuration.
        
        Supports: ollama, mock
        Swap by changing .env: LLM_PROVIDER=mock
        
        Returns:
            LLMProvider: Configured LLM implementation
        """
        if cls._llm_provider is None:
            if settings.llm_provider == "ollama":
                cls._llm_provider = OllamaLLMProvider()
            else:
                cls._llm_provider = MockLLMProvider()
        return cls._llm_provider

    @classmethod
    def get_user_repository(cls) -> Type[UserRepository]:
        """Get user repository implementation."""
        return SQLAlchemyUserRepository

    @classmethod
    def get_book_repository(cls) -> Type[IBookRepository]:
        """Get book repository implementation."""
        return SQLAlchemyBookRepository

    @classmethod
    def get_borrow_repository(cls) -> Type[BorrowRepository]:
        """Get borrow repository implementation."""
        return SQLAlchemyBorrowRepository

    @classmethod
    def get_review_repository(cls) -> Type[ReviewRepository]:
        """Get review repository implementation."""
        return SQLAlchemyReviewRepository

    @classmethod
    def get_user_preference_repository(cls) -> Type[UserPreferenceRepository]:
        """Get user preference repository implementation."""
        return SQLAlchemyUserPreferenceRepository

    @classmethod
    def get_auth_service(cls) -> Type[AuthService]:
        """Get authentication service."""
        return AuthService

    @classmethod
    def get_book_service(cls) -> Type[BookService]:
        """Get book management service."""
        return BookService

    @classmethod
    def get_review_service(cls) -> Type[ReviewService]:
        """Get review service."""
        return ReviewService

    @classmethod
    def get_recommendation_service(cls) -> Type[RecommendationService]:
        """Get recommendation service."""
        return RecommendationService
