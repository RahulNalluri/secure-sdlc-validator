from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Optional
from app.utils.time import utc_now


ALLOWED_SCAN_STATUSES = {
    "Pending",
    "Running",
    "Passed",
    "Warning",
    "Failed",
    "Completed",
}


ALLOWED_SCAN_TYPES = {
    "Project Scan",
    "API Scan",
}


@dataclass
class Scan:
    project_id: int
    scan_type: str
    score: int
    status: str
    critical_count: int = 0
    high_count: int = 0
    medium_count: int = 0
    low_count: int = 0
    id: Optional[int] = None
    started_at: datetime = field(default_factory=utc_now)
    completed_at: Optional[datetime] = None
    report_file: Optional[str] = None

    def __post_init__(self):
        self.validate()

    def validate(self):
        if not isinstance(self.project_id, int) or self.project_id <= 0:
            raise ValueError("Scan must belong to a valid project.")

        if self.scan_type not in ALLOWED_SCAN_TYPES:
            raise ValueError("Scan type must be either 'Project Scan' or 'API Scan'.")

        if not isinstance(self.score, int) or not 0 <= self.score <= 100:
            raise ValueError("Scan score must be between 0 and 100.")

        if self.status not in ALLOWED_SCAN_STATUSES:
            raise ValueError("Invalid scan status.")

        for label, value in {
            "critical_count": self.critical_count,
            "high_count": self.high_count,
            "medium_count": self.medium_count,
            "low_count": self.low_count,
        }.items():
            if not isinstance(value, int) or value < 0:
                raise ValueError(f"{label} cannot be negative.")

        if self.completed_at and self.completed_at < self.started_at:
            raise ValueError("Completed time cannot be before started time.")

    def mark_running(self):
        self.status = "Running"
        self.validate()

    def mark_completed(self, score, status):
        self.score = score
        self.status = status
        self.completed_at = utc_now()
        self.validate()

    def set_report_file(self, report_file):
        self.report_file = report_file

    def to_dict(self):
        data = asdict(self)
        data["started_at"] = self.started_at.isoformat()
        data["completed_at"] = self.completed_at.isoformat() if self.completed_at else None
        return data
