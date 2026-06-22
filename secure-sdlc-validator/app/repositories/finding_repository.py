from datetime import datetime

from app.models.finding import Finding
from app.repositories.database import get_connection
from app.utils.time import utc_now


def create_finding(finding):
    finding.validate()

    created_at = finding.created_at or utc_now()

    with get_connection() as conn:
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
                finding.category.strip(),
                finding.title.strip(),
                finding.severity,
                finding.location.strip(),
                finding.evidence.strip(),
                finding.explanation.strip(),
                finding.recommendation.strip(),
                finding.remediation_status,
                created_at.isoformat(),
                None,
            ),
        )

        finding.id = cursor.lastrowid
        finding.created_at = created_at

    return finding


def get_finding_by_id(finding_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM findings
            WHERE id = ?
            """,
            (finding_id,),
        ).fetchone()

    if not row:
        return None

    return row_to_finding(row)


def list_findings_by_scan(scan_id):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM findings
            WHERE scan_id = ?
            ORDER BY
                CASE severity
                    WHEN 'Critical' THEN 1
                    WHEN 'High' THEN 2
                    WHEN 'Medium' THEN 3
                    WHEN 'Low' THEN 4
                    ELSE 5
                END,
                created_at DESC
            """,
            (scan_id,),
        ).fetchall()

    return [row_to_finding(row) for row in rows]


def list_open_findings(limit=None):
    query = """
        SELECT *
        FROM findings
        WHERE remediation_status IN ('Open', 'In Progress')
        ORDER BY
            CASE severity
                WHEN 'Critical' THEN 1
                WHEN 'High' THEN 2
                WHEN 'Medium' THEN 3
                WHEN 'Low' THEN 4
                ELSE 5
            END,
            created_at DESC
    """

    params = ()

    if limit:
        query += " LIMIT ?"
        params = (limit,)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return [row_to_finding(row) for row in rows]


def update_remediation_status(finding_id, remediation_status):
    finding = get_finding_by_id(finding_id)

    if not finding:
        return None

    finding.remediation_status = remediation_status
    finding.validate()

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE findings
            SET remediation_status = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                finding.remediation_status,
                utc_now().isoformat(),
                finding.id,
            ),
        )

    return finding


def delete_finding(finding_id):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            DELETE FROM findings
            WHERE id = ?
            """,
            (finding_id,),
        )

    return cursor.rowcount > 0


def row_to_finding(row):
    return Finding(
        id=row["id"],
        scan_id=row["scan_id"],
        category=row["category"],
        title=row["title"],
        severity=row["severity"],
        location=row["location"],
        evidence=row["evidence"],
        explanation=row["explanation"],
        recommendation=row["recommendation"],
        remediation_status=row["remediation_status"],
        created_at=datetime.fromisoformat(row["created_at"]),
    )
