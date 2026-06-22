from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Optional
from app.utils.time import utc_now


ALLOWED_PROJECT_TYPES = {"project", "api"}


@dataclass
class Project:
    name: str
    project_type: str
    target: str
    description: str = ""
    id: Optional[int] = None
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    def __post_init__(self):
        self.validate()

    def validate(self):
        if not self.name or not self.name.strip():
            raise ValueError("Project name is required.")

        if not self.project_type or self.project_type not in ALLOWED_PROJECT_TYPES:
            raise ValueError("Project type must be either 'project' or 'api'.")

        if not self.target or not self.target.strip():
            raise ValueError("Project target is required.")

    def rename(self, new_name):
        if not new_name or not new_name.strip():
            raise ValueError("Project name is required.")

        self.name = new_name.strip()
        self.touch()

    def update_description(self, description):
        self.description = description.strip() if description else ""
        self.touch()

    def touch(self):
        self.updated_at = utc_now()

    def to_dict(self):
        data = asdict(self)
        data["created_at"] = self.created_at.isoformat()
        data["updated_at"] = self.updated_at.isoformat()
        return data
