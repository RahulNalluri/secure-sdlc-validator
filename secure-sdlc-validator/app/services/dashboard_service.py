from app.repositories.finding_repository import list_open_findings
from app.repositories.scan_repository import list_scans


def get_dashboard_summary():
    scans = list_scans()
    open_findings = list_open_findings()

    return {
        "total_scans": len(scans),
        "passed_scans": count_by_status(scans, "Passed"),
        "warning_scans": count_by_status(scans, "Warning"),
        "failed_scans": count_by_status(scans, "Failed"),
        "open_findings": len(open_findings),
        "critical_findings": count_findings_by_severity(open_findings, "Critical"),
        "high_findings": count_findings_by_severity(open_findings, "High"),
        "medium_findings": count_findings_by_severity(open_findings, "Medium"),
        "low_findings": count_findings_by_severity(open_findings, "Low"),
        "trend_labels": build_trend_labels(scans),
        "trend_scores": build_trend_scores(scans),
    }


def get_recent_open_findings(limit=10):
    return list_open_findings(limit=limit)


def count_by_status(scans, status):
    return sum(1 for scan in scans if scan.status == status)


def count_findings_by_severity(findings, severity):
    return sum(1 for finding in findings if finding.severity == severity)


def build_trend_labels(scans):
    recent_scans = list(reversed(scans[:7]))
    return [
        scan.started_at.strftime("%d %b") if scan.started_at else ""
        for scan in recent_scans
    ]


def build_trend_scores(scans):
    recent_scans = list(reversed(scans[:7]))
    return [scan.score for scan in recent_scans]