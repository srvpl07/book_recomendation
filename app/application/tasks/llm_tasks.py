"""Async LLM tasks using Celery for background processing."""

import asyncio

from sqlalchemy import select

from app.application.tasks.celery_app import celery_app
from app.core.container import Container
from app.infrastructure.database.models import BookModel
from app.infrastructure.database.session import AsyncSessionLocal


@celery_app.task(name="generate_book_summary")
def generate_book_summary(book_id: int, content: str) -> None:
    """
    Background task to generate book summary using LLM.
    
    Args:
        book_id: ID of the book
        content: Book content text
    """
    asyncio.run(_generate_summary_async(book_id, content))


async def _generate_summary_async(book_id: int, content: str) -> None:
    """Async implementation of summary generation."""
    llm_provider = Container.get_llm_provider()
    
    try:
        # Generate summary using LLM
        summary = await llm_provider.generate_summary(content, max_length=500)
        
        # Update book in database
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(BookModel).where(BookModel.id == book_id))
            book = result.scalar_one_or_none()
            
            if book:
                book.summary = summary
                await session.commit()
                
        print(f"Generated summary for book {book_id}")
    except Exception as e:
        print(f"Error generating summary for book {book_id}: {e}")


@celery_app.task(name="analyze_book_reviews")
def analyze_book_reviews(book_id: int) -> None:
    """
    Background task to analyze reviews and generate consensus using LLM.
    
    Args:
        book_id: ID of the book
    """
    asyncio.run(_analyze_reviews_async(book_id))


async def _analyze_reviews_async(book_id: int) -> None:
    """Async implementation of review analysis."""
    llm_provider = Container.get_llm_provider()
    
    try:
        async with AsyncSessionLocal() as session:
            # Get book and its reviews
            from app.infrastructure.database.models import ReviewModel
            
            book_result = await session.execute(select(BookModel).where(BookModel.id == book_id))
            book = book_result.scalar_one_or_none()
            
            if not book:
                print(f"Book {book_id} not found")
                return
            
            review_result = await session.execute(
                select(ReviewModel).where(ReviewModel.book_id == book_id)
            )
            reviews = review_result.scalars().all()
            
            if not reviews:
                # Clear analysis if no reviews
                book.review_analysis = None
                await session.commit()
                return
            
            # Extract review comments
            review_texts = [
                f"Rating: {r.rating}/5 - {r.comment or 'No comment'}"
                for r in reviews
            ]
            
            # Generate analysis
            previous_analysis = book.review_analysis
            analysis = await llm_provider.analyze_reviews(review_texts, previous_analysis)
            
            # Update book
            book.review_analysis = analysis
            await session.commit()
            
        print(f"Analyzed reviews for book {book_id}")
    except Exception as e:
        print(f"Error analyzing reviews for book {book_id}: {e}")
