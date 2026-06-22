from app.models import Project
from app.repositories.database import get_connection
from app.repositories.finding_repository import list_findings_by_scan
from app.repositories.project_repository import row_to_project
from app.repositories.scan_check_repository import list_scan_checks_by_scan
from app.repositories.scan_repository import get_scan_by_id, get_scan_summary_by_id
from app.services.scan_result_mapper import build_findings, build_scan, build_scan_checks


def save_scan_result(scanner_result, target):
    with get_connection() as conn:
        project = get_or_create_project_in_transaction(conn, scanner_result, target)

        scan = build_scan(project.id, scanner_result)
        scan = insert_scan_in_transaction(conn, scan)

        findings = build_findings(scan.id, scanner_result)
        for finding in findings:
            insert_finding_in_transaction(conn, finding)

        checks = build_scan_checks(scan.id, scanner_result)
        for check in checks:
            insert_scan_check_in_transaction(conn, check)

    return get_full_scan(scan.id)


def get_or_create_project_in_transaction(conn, scanner_result, target):
    row = conn.execute(
        """
        SELECT *
        FROM projects
        WHERE target = ?
        """,
        (target,),
    ).fetchone()

    if row:
        return row_to_project(row)

    project_type = "api" if scanner_result.get("scan_type") == "API Scan" else "project"

    project = Project(
        name=scanner_result.get("scan_name", target),
        project_type=project_type,
        target=target,
        description=f"Created automatically from {scanner_result.get('scan_type')} result.",
    )

    project.validate()

    cursor = conn.execute(
        """
        INSERT INTO projects (
            name,
            project_type,
            target,
            description,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            project.name,
            project.project_type,
            project.target,
            project.description,
            project.created_at.isoformat(),
            project.updated_at.isoformat(),
        ),
    )

    project.id = cursor.lastrowid
    return project


def insert_scan_in_transaction(conn, scan):
    scan.validate()

    cursor = conn.execute(
        """
        INSERT INTO scans (
            project_id,
            scan_type,
            score,
            status,
            critical_count,
            high_count,
            medium_count,
            low_count,
            started_at,
            completed_at,
            report_file
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            scan.project_id,
            scan.scan_type,
            scan.score,
            scan.status,
            scan.critical_count,
            scan.high_count,
            scan.medium_count,
            scan.low_count,
            scan.started_at.isoformat(),
            scan.completed_at.isoformat() if scan.completed_at else None,
            scan.report_file,
        ),
    )

    scan.id = cursor.lastrowid
    return scan


def insert_finding_in_transaction(conn, finding):
    finding.validate()

    cursor = conn.execute(
        """
        INSERT INTO findings (
            scan_id,
            category,
            title,
            severity,
            location,
            evidence,
            explanation,
            recommendation,
            remediation_status,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            finding.scan_id,
            finding.category,
            finding.title,
            finding.severity,
            finding.location,
            finding.evidence,
            finding.explanation,
            finding.recommendation,
            finding.remediation_status,
            finding.created_at.isoformat(),
            None,
        ),
    )

    finding.id = cursor.lastrowid
    return finding


def insert_scan_check_in_transaction(conn, scan_check):
    scan_check.validate()

    cursor = conn.execute(
        """
        INSERT INTO scan_checks (
            scan_id,
            check_name,
            status,
            severity,
            recommendation,
            evidence,
            checked_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            scan_check.scan_id,
            scan_check.check_name,
            scan_check.status,
            scan_check.severity,
            scan_check.recommendation,
            scan_check.evidence,
            scan_check.checked_at.isoformat(),
        ),
    )

    scan_check.id = cursor.lastrowid
    return scan_check


def get_full_scan(scan_id):
    scan = get_scan_by_id(scan_id)

    if not scan:
        return None

    summary = get_scan_summary_by_id(scan_id)
    findings = list_findings_by_scan(scan_id)
    checks = list_scan_checks_by_scan(scan_id)

    data = scan.to_dict()
    if summary:
        data.update({
            "project_name": summary.project_name,
            "project_type": summary.project_type,
            "target": summary.target,
        })
    data["findings"] = [finding.to_dict() for finding in findings]
    data["checks"] = [check.to_dict() for check in checks]

    return data
