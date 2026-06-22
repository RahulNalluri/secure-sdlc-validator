from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Optional
from app.utils.time import utc_now


ALLOWED_CHECK_STATUSES = {
    "Passed",
    "Warning",
    "Failed",
    "Skipped",
}


ALLOWED_SEVERITIES = {
    "Critical",
    "High",
    "Medium",
    "Low",
}


MAX_EVIDENCE_LENGTH = 1000


@dataclass
class ScanCheck:
    scan_id: int
    check_name: str
    status: str
    severity: str
    recommendation: str
    evidence: str = ""
    id: Optional[int] = None
    checked_at: datetime = field(default_factory=utc_now)

    def __post_init__(self):
        self.check_name = self.check_name.strip() if self.check_name else ""
        self.recommendation = self.recommendation.strip() if self.recommendation else ""
        self.evidence = self._trim_evidence(self.evidence)
        self.validate()

    def validate(self):
        if not isinstance(self.scan_id, int) or self.scan_id <= 0:
            raise ValueError("Scan check must belong to a valid scan.")

        if not self.check_name:
            raise ValueError("Check name is required.")

        if self.status not in ALLOWED_CHECK_STATUSES:
            raise ValueError("Check status must be Passed, Warning, Failed, or Skipped.")

        if self.severity not in ALLOWED_SEVERITIES:
            raise ValueError("Severity must be Critical, High, Medium, or Low.")

        if not self.recommendation:
            raise ValueError("Recommendation is required.")

    def mark_passed(self, evidence=""):
        self.status = "Passed"
        self.severity = "Low"
        self.evidence = self._trim_evidence(evidence)
        self.checked_at = utc_now()
        self.validate()

    def mark_warning(self, severity, evidence, recommendation):
        self.status = "Warning"
        self.severity = severity
        self.evidence = self._trim_evidence(evidence)
        self.recommendation = recommendation.strip() if recommendation else ""
        self.checked_at = utc_now()
        self.validate()

    def mark_failed(self, severity, evidence, recommendation):
        self.status = "Failed"
        self.severity = severity
        self.evidence = self._trim_evidence(evidence)
        self.recommendation = recommendation.strip() if recommendation else ""
        self.checked_at = utc_now()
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
        data["checked_at"] = self.checked_at.isoformat() if self.checked_at else None
        return data
