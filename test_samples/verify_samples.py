from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from werkzeug.datastructures import FileStorage

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from app.scanner.project_scanner import scan_project


def main():
    for filename in ("secure-project.zip", "warning-project.zip", "failed-project.zip"):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            with (ROOT / filename).open("rb") as stream:
                upload = FileStorage(stream=stream, filename=filename, content_type="application/zip")
                result = scan_project(upload, temp / "uploads", temp / "extracted")
        print(f"{filename}: {result['score']}/100 {result['status']} ({len(result['findings'])} findings)")


if __name__ == "__main__":
    main()
