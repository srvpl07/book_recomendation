"""Authentication API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.v1.dependencies import get_auth_service, get_current_user_id
from app.application.schemas.user import Token, UserCreate, UserLogin, UserResponse, UserUpdate
from app.application.services.auth_service import AuthService

router = APIRouter()


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    user_data: UserCreate,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    """
    Register a new user.
    
    - **email**: Valid email address (must be unique)
    - **username**: Username (min 3 chars, must be unique)
    - **password**: Password (min 8 chars)
    - **full_name**: Optional full name
    """
    user = await auth_service.register_user(
        email=user_data.email,
        username=user_data.username,
        password=user_data.password,
        full_name=user_data.full_name,
    )
    
    return UserResponse.model_validate(user)


@router.post("/login", response_model=Token)
async def login(
    credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),
) -> Token:
    """
    Login and receive JWT access token.
    
    - **username**: Your username
    - **password**: Your password
    
    Returns JWT token for authentication in subsequent requests.
    """
    user = await auth_service.authenticate_user(
        username=credentials.username,
        password=credentials.password,
    )
    
    access_token = auth_service.create_token(user)
    
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    user_id: int = Depends(get_current_user_id),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    """Get current authenticated user profile."""
    user = await auth_service.get_user_by_id(user_id)
    return UserResponse.model_validate(user)


@router.put("/me", response_model=UserResponse)
async def update_profile(
    update_data: UserUpdate,
    user_id: int = Depends(get_current_user_id),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    """
    Update current user profile.
    
    - **email**: New email (optional)
    - **full_name**: New full name (optional)
    """
    user = await auth_service.update_user(
        user_id=user_id,
        email=update_data.email,
        full_name=update_data.full_name,
    )
    
    return UserResponse.model_validate(user)
