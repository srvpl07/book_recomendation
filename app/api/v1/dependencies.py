"""API dependencies for dependency injection and authentication."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.auth_service import AuthService
from app.application.services.book_service import BookService
from app.application.services.recommendation_service import RecommendationService
from app.application.services.review_service import ReviewService
from app.core.container import Container
from app.core.security import decode_access_token
from app.infrastructure.database.session import get_db

# Security scheme
security = HTTPBearer()


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> int:
    """
    Extract and validate user ID from JWT token.
    
    Args:
        credentials: HTTP Bearer token credentials
        
    Returns:
        int: Authenticated user ID
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    return int(user_id)


async def get_auth_service(
    db: AsyncSession = Depends(get_db),
) -> AuthService:
    """Get auth service with injected dependencies."""
    user_repo_class = Container.get_user_repository()
    preference_repo_class = Container.get_user_preference_repository()
    
    return AuthService(
        user_repo=user_repo_class(db),
        preference_repo=preference_repo_class(db),
    )


async def get_book_service(
    db: AsyncSession = Depends(get_db),
) -> BookService:
    """Get book service with injected dependencies."""
    book_repo_class = Container.get_book_repository()
    borrow_repo_class = Container.get_borrow_repository()
    storage = Container.get_storage_provider()
    llm = Container.get_llm_provider()
    
    return BookService(
        book_repo=book_repo_class(db),
        borrow_repo=borrow_repo_class(db),
        storage=storage,
        llm=llm,
    )


async def get_review_service(
    db: AsyncSession = Depends(get_db),
) -> ReviewService:
    """Get review service with injected dependencies."""
    review_repo_class = Container.get_review_repository()
    borrow_repo_class = Container.get_borrow_repository()
    llm = Container.get_llm_provider()
    
    return ReviewService(
        review_repo=review_repo_class(db),
        borrow_repo=borrow_repo_class(db),
        llm=llm,
    )


async def get_recommendation_service(
    db: AsyncSession = Depends(get_db),
) -> RecommendationService:
    """Get recommendation service with injected dependencies."""
    book_repo_class = Container.get_book_repository()
    borrow_repo_class = Container.get_borrow_repository()
    review_repo_class = Container.get_review_repository()
    preference_repo_class = Container.get_user_preference_repository()
    
    return RecommendationService(
        book_repo=book_repo_class(db),
        borrow_repo=borrow_repo_class(db),
        review_repo=review_repo_class(db),
        preference_repo=preference_repo_class(db),
    )
