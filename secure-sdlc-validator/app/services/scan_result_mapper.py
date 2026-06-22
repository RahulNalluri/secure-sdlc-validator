from app.models import Finding, Scan, ScanCheck
from app.utils.time import utc_now


def count_findings_by_severity(findings, severity):
    return sum(1 for finding in findings if finding.get("severity") == severity)


def build_scan(project_id, scanner_result):
    findings = scanner_result.get("findings", [])
    completed_at = utc_now()

    return Scan(
        project_id=project_id,
        scan_type=scanner_result["scan_type"],
        score=scanner_result["score"],
        status=scanner_result["status"],
        critical_count=count_findings_by_severity(findings, "Critical"),
        high_count=count_findings_by_severity(findings, "High"),
        medium_count=count_findings_by_severity(findings, "Medium"),
        low_count=count_findings_by_severity(findings, "Low"),
        started_at=completed_at,
        completed_at=completed_at,
    )


def build_findings(scan_id, scanner_result):
    findings = []

    for item in scanner_result.get("findings", []):
        findings.append(
            Finding(
                scan_id=scan_id,
                category=item.get("category", "General"),
                title=item.get("title", "Untitled Finding"),
                severity=item.get("severity", "Low"),
                location=item.get("location", "N/A"),
                evidence=item.get("evidence", "Rule matched at " + item.get("location", "unknown location")),
                explanation=item.get("explanation", "No explanation provided."),
                recommendation=item.get("recommendation", "Review and remediate this issue."),
            )
        )

    return findings


def build_scan_checks(scan_id, scanner_result):
    checks = []

    for item in scanner_result.get("checks", []):
        checks.append(
            ScanCheck(
                scan_id=scan_id,
                check_name=item.get("name", "General Check"),
                status=item.get("status", "Passed"),
                severity=item.get("severity", "Low"),
                recommendation=item.get("recommendation", "No recommendation."),
                evidence=item.get("evidence", ""),
            )
        )

    return checks
