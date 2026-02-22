"""User domain entity."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    """User entity representing a library member."""

    id: Optional[int]
    email: str
    username: str
    hashed_password: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        """Validate user entity."""
        if not self.email or "@" not in self.email:
            raise ValueError("Invalid email address")
        if not self.username or len(self.username) < 3:
            raise ValueError("Username must be at least 3 characters")
