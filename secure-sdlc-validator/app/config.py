import os
import socket
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", "100"))


class Config:
    APP_NAME = "Secure SDLC Validator"
    SECRET_KEY = os.environ.get("SECRET_KEY", "secure-sdlc-local-development-key")
    MAX_UPLOAD_MB = MAX_UPLOAD_MB
    MAX_CONTENT_LENGTH = MAX_UPLOAD_MB * 1024 * 1024
    ALLOW_PRIVATE_API_TARGETS = os.environ.get("ALLOW_PRIVATE_API_TARGETS", "false").lower() == "true"
    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@example.com")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    INSTANCE_DIR = BASE_DIR / "instance"
    UPLOAD_DIR = BASE_DIR / "uploads"
    EXTRACTED_DIR = BASE_DIR / "extracted"
    REPORT_DIR = BASE_DIR / "app" / "static" / "reports"
    DATABASE_PATH = INSTANCE_DIR / "secure_sdlc.db"


def preferred_port():
    for port in (5000, 5001, 5002):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return 0
