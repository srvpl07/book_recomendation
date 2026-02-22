"""Recommendation API endpoints."""

from fastapi import APIRouter, Depends

from app.api.v1.dependencies import get_current_user_id, get_recommendation_service
from app.application.schemas.review import RecommendationResponse
from app.application.services.recommendation_service import RecommendationService

router = APIRouter()


@router.get("", response_model=RecommendationResponse)
async def get_recommendations(
    limit: int = 10,
    user_id: int = Depends(get_current_user_id),
    recommendation_service: RecommendationService = Depends(get_recommendation_service),
) -> RecommendationResponse:
    """
    Get personalized book recommendations using ML.
    
    - Uses hybrid approach: Content-based + Collaborative filtering
    - Considers user preferences, borrowing history, and ratings
    - Filters out already borrowed books
    
    Parameters:
    - **limit**: Maximum number of recommendations (default: 10)
    
    Returns personalized book suggestions with explanation for each recommendation.
    """
    recommendations = await recommendation_service.get_recommendations(
        user_id=user_id,
        limit=limit,
    )
    
    return RecommendationResponse(recommendations=recommendations)
