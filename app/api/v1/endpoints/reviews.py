"""Review API endpoints."""

from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.dependencies import get_current_user_id, get_review_service
from app.application.schemas.review import ReviewAnalysisResponse, ReviewCreate, ReviewResponse, ReviewUpdate
from app.application.services.review_service import ReviewService
from app.infrastructure.database.session import get_db

router = APIRouter()


@router.post("/{book_id}/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(
    book_id: int,
    review_data: ReviewCreate,
    user_id: int = Depends(get_current_user_id),
    review_service: ReviewService = Depends(get_review_service),
) -> ReviewResponse:
    """
    Submit a review for a book.
    
    - **rating**: Rating from 1 to 5 (required)
    - **comment**: Review comment (optional)
    
    Constraint: Users can only review books they have borrowed.
    Triggers async LLM analysis to update review consensus.
    """
    review = await review_service.create_review(
        user_id=user_id,
        book_id=book_id,
        rating=review_data.rating,
        comment=review_data.comment,
    )
    
    return ReviewResponse.model_validate(review)


@router.get("/{book_id}/reviews", response_model=List[ReviewResponse])
async def get_book_reviews(
    book_id: int,
    review_service: ReviewService = Depends(get_review_service),
) -> List[ReviewResponse]:
    """Get all reviews for a book."""
    reviews = await review_service.get_book_reviews(book_id)
    return [ReviewResponse.model_validate(review) for review in reviews]


@router.get("/{book_id}/analysis", response_model=ReviewAnalysisResponse)
async def get_review_analysis(
    book_id: int,
    review_service: ReviewService = Depends(get_review_service),
    db: AsyncSession = Depends(get_db),
) -> ReviewAnalysisResponse:
    """
    Get GenAI-aggregated summary of all reviews.
    
    Returns:
    - Total number of reviews
    - Average rating
    - LLM-generated consensus summary of reader opinions
    """
    analysis = await review_service.get_review_analysis(book_id, db)
    return ReviewAnalysisResponse(**analysis)


@router.put("/reviews/{review_id}", response_model=ReviewResponse)
async def update_review(
    review_id: int,
    review_data: ReviewUpdate,
    user_id: int = Depends(get_current_user_id),
    review_service: ReviewService = Depends(get_review_service),
) -> ReviewResponse:
    """
    Update your review.
    
    - Users can only update their own reviews
    - Triggers async LLM analysis update
    """
    review = await review_service.update_review(
        review_id=review_id,
        user_id=user_id,
        rating=review_data.rating,
        comment=review_data.comment,
    )
    
    return ReviewResponse.model_validate(review)


@router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_review(
    review_id: int,
    user_id: int = Depends(get_current_user_id),
    review_service: ReviewService = Depends(get_review_service),
) -> None:
    """Delete your review."""
    await review_service.delete_review(review_id=review_id, user_id=user_id)
