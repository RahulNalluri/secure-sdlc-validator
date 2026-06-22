from datetime import datetime

from app.models.project import Project
from app.repositories.database import get_connection
from app.utils.time import utc_now


def create_project(project):
    project.validate()

    now = utc_now()

    with get_connection() as conn:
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
                project.name.strip(),
                project.project_type,
                project.target.strip(),
                project.description.strip(),
                now.isoformat(),
                now.isoformat(),
            ),
        )

        project.id = cursor.lastrowid
        project.created_at = now
        project.updated_at = now

    return project


def get_project_by_id(project_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM projects
            WHERE id = ?
            """,
            (project_id,),
        ).fetchone()

    if not row:
        return None

    return row_to_project(row)


def get_project_by_target(target):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM projects
            WHERE target = ?
            """,
            (target,),
        ).fetchone()

    if not row:
        return None

    return row_to_project(row)


def list_projects(limit=None):
    query = """
        SELECT *
        FROM projects
        ORDER BY created_at DESC
    """

    params = ()

    if limit:
        query += " LIMIT ?"
        params = (limit,)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return [row_to_project(row) for row in rows]


def update_project(project):
    if project.id is None:
        raise ValueError("Project ID is required for update.")

    project.validate()
    project.updated_at = utc_now()

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE projects
            SET name = ?,
                project_type = ?,
                target = ?,
                description = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                project.name.strip(),
                project.project_type,
                project.target.strip(),
                project.description.strip(),
                project.updated_at.isoformat(),
                project.id,
            ),
        )

    return project


def delete_project(project_id):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            DELETE FROM projects
            WHERE id = ?
            """,
            (project_id,),
        )

    return cursor.rowcount > 0


def row_to_project(row):
    return Project(
        id=row["id"],
        name=row["name"],
        project_type=row["project_type"],
        target=row["target"],
        description=row["description"],
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
    )
