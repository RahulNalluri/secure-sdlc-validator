import sqlite3
from pathlib import Path


DB_PATH = Path("instance") / "secure_sdlc.db"


class ManagedConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            if exc_type is None:
                self.commit()
            else:
                self.rollback()
        finally:
            self.close()
        return False


def set_database_path(path):
    global DB_PATH
    DB_PATH = Path(path)


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH, factory=ManagedConnection)
    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")

    return conn


def init_database(db_path=None):
    if db_path is not None:
        set_database_path(db_path)

    with get_connection() as conn:
        create_users_table(conn)
        create_projects_table(conn)
        create_scans_table(conn)
        create_findings_table(conn)
        create_scan_checks_table(conn)
        create_indexes(conn)


def reset_database(db_path=None):
    """
    Development-only reset.

    Use this while building the project from scratch.
    It drops the new architecture tables and recreates them cleanly.
    Do not use this once real user data matters.
    """
    if db_path is not None:
        set_database_path(db_path)

    with get_connection() as conn:
        conn.execute("DROP TABLE IF EXISTS scan_checks")
        conn.execute("DROP TABLE IF EXISTS findings")
        conn.execute("DROP TABLE IF EXISTS scans")
        conn.execute("DROP TABLE IF EXISTS projects")
        conn.execute("DROP TABLE IF EXISTS users")

    init_database()


def create_users_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            display_name TEXT NOT NULL CHECK(length(trim(display_name)) > 0),
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'analyst' CHECK(role IN ('admin', 'analyst', 'viewer')),
            is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
            created_at TEXT NOT NULL
        )
        """
    )


def create_projects_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL CHECK(length(trim(name)) > 0),
            project_type TEXT NOT NULL CHECK(project_type IN ('project', 'api')),
            target TEXT NOT NULL CHECK(length(trim(target)) > 0),
            description TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )


def create_scans_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            scan_type TEXT NOT NULL CHECK(scan_type IN ('Project Scan', 'API Scan')),
            score INTEGER NOT NULL CHECK(score >= 0 AND score <= 100),
            status TEXT NOT NULL CHECK(status IN (
                'Pending',
                'Running',
                'Passed',
                'Warning',
                'Failed',
                'Completed'
            )),
            critical_count INTEGER NOT NULL DEFAULT 0 CHECK(critical_count >= 0),
            high_count INTEGER NOT NULL DEFAULT 0 CHECK(high_count >= 0),
            medium_count INTEGER NOT NULL DEFAULT 0 CHECK(medium_count >= 0),
            low_count INTEGER NOT NULL DEFAULT 0 CHECK(low_count >= 0),
            started_at TEXT NOT NULL,
            completed_at TEXT,
            report_file TEXT,
            FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
        )
        """
    )


def create_findings_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_id INTEGER NOT NULL,
            category TEXT NOT NULL CHECK(length(trim(category)) > 0),
            title TEXT NOT NULL CHECK(length(trim(title)) > 0),
            severity TEXT NOT NULL CHECK(severity IN ('Critical', 'High', 'Medium', 'Low')),
            location TEXT NOT NULL CHECK(length(trim(location)) > 0),
            evidence TEXT NOT NULL DEFAULT '',
            explanation TEXT NOT NULL CHECK(length(trim(explanation)) > 0),
            recommendation TEXT NOT NULL CHECK(length(trim(recommendation)) > 0),
            remediation_status TEXT NOT NULL DEFAULT 'Open' CHECK(remediation_status IN (
                'Open',
                'In Progress',
                'Fixed',
                'Accepted Risk'
            )),
            created_at TEXT NOT NULL,
            updated_at TEXT,
            FOREIGN KEY(scan_id) REFERENCES scans(id) ON DELETE CASCADE
        )
        """
    )


def create_scan_checks_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS scan_checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_id INTEGER NOT NULL,
            check_name TEXT NOT NULL CHECK(length(trim(check_name)) > 0),
            status TEXT NOT NULL CHECK(status IN ('Passed', 'Warning', 'Failed', 'Skipped')),
            severity TEXT NOT NULL CHECK(severity IN ('Critical', 'High', 'Medium', 'Low')),
            recommendation TEXT NOT NULL CHECK(length(trim(recommendation)) > 0),
            evidence TEXT NOT NULL DEFAULT '',
            checked_at TEXT NOT NULL,
            FOREIGN KEY(scan_id) REFERENCES scans(id) ON DELETE CASCADE
        )
        """
    )


def create_indexes(conn):
    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_projects_type
        ON projects(project_type)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_scans_project_id
        ON scans(project_id)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_scans_status
        ON scans(status)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_scans_started_at
        ON scans(started_at)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_findings_scan_id
        ON findings(scan_id)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_findings_severity
        ON findings(severity)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_findings_remediation_status
        ON findings(remediation_status)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_scan_checks_scan_id
        ON scan_checks(scan_id)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_scan_checks_status
        ON scan_checks(status)
        """
    )
