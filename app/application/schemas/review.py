"""Review related Pydantic schemas for API validation."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    """Schema for review creation."""

    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class ReviewUpdate(BaseModel):
    """Schema for review update."""

    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None


class ReviewResponse(BaseModel):
    """Schema for review response."""

    id: int
    user_id: int
    book_id: int
    rating: int
    comment: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReviewAnalysisResponse(BaseModel):
    """Schema for aggregated review analysis."""

    book_id: int
    total_reviews: int
    average_rating: float
    consensus_summary: Optional[str] = None


class BookRecommendation(BaseModel):
    """Schema for book recommendation."""

    book_id: int
    title: str
    author: str
    score: float
    reason: str


class RecommendationResponse(BaseModel):
    """Schema for recommendation API response."""

    recommendations: List[BookRecommendation]
