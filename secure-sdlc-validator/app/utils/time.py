from datetime import UTC, datetime


def utc_now():
    """Return UTC as a naive datetime for compatibility with existing SQLite rows."""
    return datetime.now(UTC).replace(tzinfo=None)
