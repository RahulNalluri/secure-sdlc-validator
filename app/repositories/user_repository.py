from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from app.models.user import User
from app.repositories.database import get_connection


def ensure_default_admin(email, password):
    existing = get_user_by_email(email)
    if existing:
        return existing
    user = User(
        email=email,
        display_name="Administrator",
        password_hash=generate_password_hash(password),
        role="admin",
    )
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO users (email, display_name, password_hash, role, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user.email, user.display_name, user.password_hash, user.role, 1, user.created_at.isoformat()),
        )
        user.id = cursor.lastrowid
    return user


def get_user_by_email(email):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ? COLLATE NOCASE", (email.strip(),)).fetchone()
    return _row_to_user(row) if row else None


def get_user_by_id(user_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return _row_to_user(row) if row else None


def authenticate(email, password):
    user = get_user_by_email(email)
    if not user or not user.is_active or not check_password_hash(user.password_hash, password):
        return None
    return user


def _row_to_user(row):
    return User(
        id=row["id"], email=row["email"], display_name=row["display_name"], password_hash=row["password_hash"],
        role=row["role"], is_active=bool(row["is_active"]), created_at=datetime.fromisoformat(row["created_at"]),
    )
