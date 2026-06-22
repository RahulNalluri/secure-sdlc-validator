import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from werkzeug.datastructures import FileStorage

from app import create_app
from app.config import Config
from app.repositories.database import get_connection, reset_database
from app.repositories.user_repository import ensure_default_admin
from app.scanner.api_scanner import scan_api
from app.scanner.project_scanner import scan_project
from app.services.scan_service import get_full_scan, save_scan_result


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-key"
    ALLOW_PRIVATE_API_TARGETS = False


class ValidatorTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        root = Path(cls.temp.name)
        TestConfig.INSTANCE_DIR = root / "instance"
        TestConfig.DATABASE_PATH = TestConfig.INSTANCE_DIR / "test.db"
        TestConfig.UPLOAD_DIR = root / "uploads"
        TestConfig.EXTRACTED_DIR = root / "extracted"
        TestConfig.REPORT_DIR = root / "reports"
        cls.app = create_app(TestConfig)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        reset_database(TestConfig.DATABASE_PATH)
        ensure_default_admin("admin@example.com", "admin123")
        self.client = self.app.test_client()

    def login(self):
        self.client.get("/")
        with self.client.session_transaction() as session:
            token = session["csrf_token"]
        return self.client.post(
            "/",
            data={"csrf_token": token, "email": "admin@example.com", "password": "admin123"},
        )

    @staticmethod
    def sample_result():
        return {
            "scan_name": "Test API",
            "scan_type": "API Scan",
            "score": 90,
            "status": "Passed",
            "findings": [{
                "category": "API Security", "title": "Missing header", "severity": "Low",
                "location": "example.test", "evidence": "Header absent", "explanation": "A header is missing.",
                "recommendation": "Add the header.",
            }],
            "checks": [{
                "name": "API Security", "status": "Warning", "severity": "Low",
                "evidence": "Header absent", "recommendation": "Add the header.",
            }],
        }

    def test_authentication_csrf_and_protected_pages(self):
        self.assertEqual(self.client.get("/dashboard").status_code, 302)
        self.assertEqual(self.client.post("/", data={}).status_code, 400)
        self.assertEqual(self.login().status_code, 302)
        scan = save_scan_result(self.sample_result(), "https://example.test")
        paths = [
            "/dashboard", "/new-scan", "/history", "/projects", "/projects/1", "/settings",
            f"/scanning/{scan['id']}", f"/report/{scan['id']}", f"/report/{scan['id']}/details",
        ]
        self.assertEqual({path: self.client.get(path).status_code for path in paths}, {path: 200 for path in paths})
        response = self.client.get(f"/download/{scan['id']}")
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response.headers["Content-Disposition"])
        response.close()

    def test_scan_service_persists_normalized_result(self):
        stored = save_scan_result(self.sample_result(), "https://example.test")
        loaded = get_full_scan(stored["id"])
        self.assertEqual(loaded["project_name"], "Test API")
        self.assertEqual(len(loaded["findings"]), 1)
        self.assertEqual(len(loaded["checks"]), 1)
        self.assertIsNotNone(loaded["completed_at"])

    def test_api_scanner_blocks_private_targets(self):
        with self.assertRaisesRegex(ValueError, "blocked"):
            scan_api("http://127.0.0.1:5000")

    def test_project_scanner_rejects_path_traversal(self):
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as zipped:
            zipped.writestr("../escape.py", "password = 'secret'")
        archive.seek(0)
        upload = FileStorage(stream=archive, filename="unsafe.zip", content_type="application/zip")
        with self.assertRaisesRegex(ValueError, "unsafe paths"):
            scan_project(upload, TestConfig.UPLOAD_DIR, TestConfig.EXTRACTED_DIR)

    def test_api_scanner_records_headers_and_skipped_scope(self):
        class Response:
            status_code = 200
            url = "https://example.test/health"
            headers = {"X-Content-Type-Options": "nosniff"}
            is_redirect = False
            is_permanent_redirect = False
            def close(self):
                pass

        class Session:
            def __init__(self):
                self.headers = {}
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def get(self, *args, **kwargs):
                return Response()

        with patch("app.scanner.api_scanner.socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 443))]), patch("app.scanner.api_scanner.requests.Session", Session):
            result = scan_api("https://example.test/health")
        statuses = {check["name"]: check["status"] for check in result["checks"]}
        self.assertEqual(statuses["Secure Coding"], "Skipped")
        self.assertEqual(statuses["API Security"], "Warning")

    def test_scan_transaction_rolls_back_on_invalid_finding(self):
        result = self.sample_result()
        result["findings"].append({"category": "API Security", "title": "", "severity": "Low"})
        with self.assertRaises(ValueError):
            save_scan_result(result, "https://rollback.test")
        with get_connection() as conn:
            count = conn.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main()
