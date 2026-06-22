from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from app.utils.time import utc_now


@dataclass
class User:
    email: str
    display_name: str
    password_hash: str
    role: str = "analyst"
    is_active: bool = True
    id: Optional[int] = None
    created_at: datetime = field(default_factory=utc_now)

    def __post_init__(self):
        self.email = self.email.strip().lower() if self.email else ""
        self.display_name = self.display_name.strip() if self.display_name else ""
        if "@" not in self.email or not self.display_name or not self.password_hash:
            raise ValueError("A valid email, display name, and password hash are required.")

    def to_public_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "display_name": self.display_name,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
        }
