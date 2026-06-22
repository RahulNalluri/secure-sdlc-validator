from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ScanSummary:
    id: int
    project_id: int
    project_name: str
    project_type: str
    target: str
    scan_type: str
    score: int
    status: str
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    started_at: datetime
    completed_at: Optional[datetime] = None
    report_file: Optional[str] = None

    def to_dict(self):
        data = asdict(self)
        data["started_at"] = self.started_at.isoformat() if self.started_at else None
        data["completed_at"] = self.completed_at.isoformat() if self.completed_at else None
        return data