from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Optional
from app.utils.time import utc_now


ALLOWED_SEVERITIES = {
    "Critical",
    "High",
    "Medium",
    "Low",
}


ALLOWED_REMEDIATION_STATUSES = {
    "Open",
    "In Progress",
    "Fixed",
    "Accepted Risk",
}


MAX_EVIDENCE_LENGTH = 1000


@dataclass
class Finding:
    scan_id: int
    category: str
    title: str
    severity: str
    location: str
    evidence: str
    explanation: str
    recommendation: str
    remediation_status: str = "Open"
    id: Optional[int] = None
    created_at: datetime = field(default_factory=utc_now)

    def __post_init__(self):
        self.evidence = self._trim_evidence(self.evidence)
        self.validate()

    def validate(self):
        if not isinstance(self.scan_id, int) or self.scan_id <= 0:
            raise ValueError("Finding must belong to a valid scan.")

        if not self.category or not self.category.strip():
            raise ValueError("Finding category is required.")

        if not self.title or not self.title.strip():
            raise ValueError("Finding title is required.")

        if self.severity not in ALLOWED_SEVERITIES:
            raise ValueError("Finding severity must be Critical, High, Medium, or Low.")

        if not self.location or not self.location.strip():
            raise ValueError("Finding location is required.")

        if not self.explanation or not self.explanation.strip():
            raise ValueError("Finding explanation is required.")

        if not self.recommendation or not self.recommendation.strip():
            raise ValueError("Finding recommendation is required.")

        if self.remediation_status not in ALLOWED_REMEDIATION_STATUSES:
            raise ValueError("Invalid remediation status.")

    def mark_in_progress(self):
        self.remediation_status = "In Progress"
        self.validate()

    def mark_fixed(self):
        self.remediation_status = "Fixed"
        self.validate()

    def accept_risk(self):
        self.remediation_status = "Accepted Risk"
        self.validate()

    def _trim_evidence(self, evidence):
        if not evidence:
            return ""

        evidence = str(evidence).strip()

        if len(evidence) > MAX_EVIDENCE_LENGTH:
            return evidence[:MAX_EVIDENCE_LENGTH] + "...[truncated]"

        return evidence

    def to_dict(self):
        data = asdict(self)
        data["created_at"] = self.created_at.isoformat()
        return data
