from datetime import datetime

from app.models.scan_check import ScanCheck
from app.repositories.database import get_connection
from app.utils.time import utc_now


def create_scan_check(scan_check):
    scan_check.validate()

    checked_at = scan_check.checked_at or utc_now()

    with get_connection() as conn:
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
                scan_check.check_name.strip(),
                scan_check.status,
                scan_check.severity,
                scan_check.recommendation.strip(),
                scan_check.evidence.strip(),
                checked_at.isoformat(),
            ),
        )

        scan_check.id = cursor.lastrowid
        scan_check.checked_at = checked_at

    return scan_check


def get_scan_check_by_id(scan_check_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM scan_checks
            WHERE id = ?
            """,
            (scan_check_id,),
        ).fetchone()

    if not row:
        return None

    return row_to_scan_check(row)


def list_scan_checks_by_scan(scan_id):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM scan_checks
            WHERE scan_id = ?
            ORDER BY id ASC
            """,
            (scan_id,),
        ).fetchall()

    return [row_to_scan_check(row) for row in rows]


def delete_scan_check(scan_check_id):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            DELETE FROM scan_checks
            WHERE id = ?
            """,
            (scan_check_id,),
        )

    return cursor.rowcount > 0


def row_to_scan_check(row):
    return ScanCheck(
        id=row["id"],
        scan_id=row["scan_id"],
        check_name=row["check_name"],
        status=row["status"],
        severity=row["severity"],
        recommendation=row["recommendation"],
        evidence=row["evidence"],
        checked_at=datetime.fromisoformat(row["checked_at"]),
    )
