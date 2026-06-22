from datetime import datetime
from app.models.scan_summary import ScanSummary

from app.models.scan import Scan
from app.repositories.database import get_connection
from app.utils.time import utc_now


def create_scan(scan):
    scan.validate()

    started_at = scan.started_at or utc_now()

    with get_connection() as conn:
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
                started_at.isoformat(),
                scan.completed_at.isoformat() if scan.completed_at else None,
                scan.report_file,
            ),
        )

        scan.id = cursor.lastrowid
        scan.started_at = started_at

    return scan


def get_scan_by_id(scan_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM scans
            WHERE id = ?
            """,
            (scan_id,),
        ).fetchone()

    if not row:
        return None

    return row_to_scan(row)


def list_scans(limit=None):
    query = """
        SELECT *
        FROM scans
        ORDER BY started_at DESC
    """

    params = ()

    if limit:
        query += " LIMIT ?"
        params = (limit,)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return [row_to_scan(row) for row in rows]


def list_scans_by_project(project_id):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM scans
            WHERE project_id = ?
            ORDER BY started_at DESC
            """,
            (project_id,),
        ).fetchall()

    return [row_to_scan(row) for row in rows]


def update_scan(scan):
    if scan.id is None:
        raise ValueError("Scan ID is required for update.")

    scan.validate()

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE scans
            SET project_id = ?,
                scan_type = ?,
                score = ?,
                status = ?,
                critical_count = ?,
                high_count = ?,
                medium_count = ?,
                low_count = ?,
                started_at = ?,
                completed_at = ?,
                report_file = ?
            WHERE id = ?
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
                scan.id,
            ),
        )

    return scan


def update_report_file(scan_id, report_file):
    scan = get_scan_by_id(scan_id)

    if not scan:
        return False

    scan.report_file = report_file
    update_scan(scan)

    return True


def delete_scan(scan_id):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            DELETE FROM scans
            WHERE id = ?
            """,
            (scan_id,),
        )

    return cursor.rowcount > 0


def row_to_scan(row):
    return Scan(
        id=row["id"],
        project_id=row["project_id"],
        scan_type=row["scan_type"],
        score=row["score"],
        status=row["status"],
        critical_count=row["critical_count"],
        high_count=row["high_count"],
        medium_count=row["medium_count"],
        low_count=row["low_count"],
        started_at=datetime.fromisoformat(row["started_at"]),
        completed_at=datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None,
        report_file=row["report_file"],
    )
    
def list_scan_summaries(limit=None):
    query = """
        SELECT
            scans.id,
            scans.project_id,
            projects.name AS project_name,
            projects.project_type,
            projects.target,
            scans.scan_type,
            scans.score,
            scans.status,
            scans.critical_count,
            scans.high_count,
            scans.medium_count,
            scans.low_count,
            scans.started_at,
            scans.completed_at,
            scans.report_file
        FROM scans
        INNER JOIN projects
            ON projects.id = scans.project_id
        ORDER BY scans.started_at DESC
    """

    params = ()

    if limit:
        query += " LIMIT ?"
        params = (limit,)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return [row_to_scan_summary(row) for row in rows]


def get_scan_summary_by_id(scan_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                scans.id,
                scans.project_id,
                projects.name AS project_name,
                projects.project_type,
                projects.target,
                scans.scan_type,
                scans.score,
                scans.status,
                scans.critical_count,
                scans.high_count,
                scans.medium_count,
                scans.low_count,
                scans.started_at,
                scans.completed_at,
                scans.report_file
            FROM scans
            INNER JOIN projects
                ON projects.id = scans.project_id
            WHERE scans.id = ?
            """,
            (scan_id,),
        ).fetchone()

    if not row:
        return None

    return row_to_scan_summary(row)


def row_to_scan_summary(row):
    return ScanSummary(
        id=row["id"],
        project_id=row["project_id"],
        project_name=row["project_name"],
        project_type=row["project_type"],
        target=row["target"],
        scan_type=row["scan_type"],
        score=row["score"],
        status=row["status"],
        critical_count=row["critical_count"],
        high_count=row["high_count"],
        medium_count=row["medium_count"],
        low_count=row["low_count"],
        started_at=datetime.fromisoformat(row["started_at"]),
        completed_at=datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None,
        report_file=row["report_file"],
    )
