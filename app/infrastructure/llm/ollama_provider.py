"""Ollama LLM provider implementation using Llama 3."""

from __future__ import annotations

import json
from typing import Optional

import httpx

from app.core.config import settings
from app.domain.interfaces.llm import LLMProvider


class OllamaLLMProvider(LLMProvider):
    """Ollama LLM provider using Llama 3 model."""

    def __init__(self) -> None:
        """Initialize Ollama provider."""
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.timeout = 120.0

    async def generate_summary(self, content: str, max_length: int = 500) -> str:
        """Generate book summary using Llama 3."""
        # Limit content size for summarization
        content_preview = content[:5000] if len(content) > 5000 else content
        
        prompt = f"""Please provide a concise summary of the following book content in approximately {max_length} characters. Focus on the main themes, plot, and key points.

Book Content:
{content_preview}

Summary:"""

        try:
            return await self._generate(prompt)
        except Exception as e:
            return f"Error generating summary: {str(e)}"

    async def analyze_reviews(
        self, reviews: list[str], previous_analysis: Optional[str] = None
    ) -> str:
        """Analyze reviews and generate rolling consensus."""
        reviews_text = "\n".join([f"- {review}" for review in reviews])
        
        if previous_analysis:
            prompt = f"""Previous reader consensus:
{previous_analysis}

New reviews:
{reviews_text}

Update the consensus to incorporate these new reviews. Provide a balanced summary of what readers think about this book, highlighting common themes, praises, and criticisms.

Updated Consensus:"""
        else:
            prompt = f"""Analyze the following book reviews and create a consensus summary of reader opinions. Highlight common themes, praises, and criticisms.

Reviews:
{reviews_text}

Reader Consensus:"""

        try:
            return await self._generate(prompt)
        except Exception as e:
            return f"Error analyzing reviews: {str(e)}"

    async def extract_metadata(self, content: str) -> dict[str, list[str]]:
        """Extract genres, themes, and tags from book content."""
        content_preview = content[:3000] if len(content) > 3000 else content
        
        prompt = f"""Analyze the following book content and extract:
1. Genres (e.g., fiction, mystery, romance, sci-fi)
2. Major themes (e.g., love, betrayal, redemption)
3. Content tags (e.g., fast-paced, character-driven, philosophical)

Return ONLY a JSON object with keys: genres, themes, tags (each with a list of strings).

Book Content:
{content_preview}

JSON:"""

        try:
            response = await self._generate(prompt)
            # Try to parse JSON from response
            metadata = json.loads(response)
            return {
                "genres": metadata.get("genres", []),
                "themes": metadata.get("themes", []),
                "tags": metadata.get("tags", []),
            }
        except Exception:
            # Return defaults if parsing fails
            return {"genres": [], "themes": [], "tags": []}

    def is_available(self) -> bool:
        """Check if Ollama is available."""
        try:
            response = httpx.get(f"{self.base_url}/api/tags", timeout=5.0)
            return response.status_code == 200
        except Exception:
            return False

    async def _generate(self, prompt: str) -> str:
        """Generate response using Ollama API."""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                    },
                },
            )
            
            response.raise_for_status()
            result = response.json()
            return result.get("response", "").strip()
