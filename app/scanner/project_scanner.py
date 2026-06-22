import re
import shutil
import stat
import uuid
import zipfile
from pathlib import Path, PurePosixPath

from werkzeug.utils import secure_filename

from .scoring import calculate_score, status_from_score, summarize_checks


MAX_ARCHIVE_FILES = 5000
MAX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024
MAX_SOURCE_BYTES = 2 * 1024 * 1024
IGNORED_DIRECTORIES = {".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__"}
TEXT_EXTENSIONS = {".py", ".js", ".ts", ".java", ".php", ".env", ".txt", ".json", ".yml", ".yaml", ".ini", ".cfg", ".md"}

SECRET_PATTERNS = {
    "Hardcoded password": re.compile(r"(?im)^\s*(?:password|passwd|pwd)\s*=\s*['\"][^'\"]{3,}['\"]"),
    "Hardcoded API key": re.compile(r"(?im)^\s*(?:api_key|apikey|access_key)\s*=\s*['\"][^'\"]{6,}['\"]"),
    "Hardcoded secret": re.compile(r"(?im)^\s*(?:secret|client_secret)\s*=\s*['\"][^'\"]{6,}['\"]"),
    "Hardcoded token": re.compile(r"(?im)^\s*(?:token|auth_token)\s*=\s*['\"][^'\"]{6,}['\"]"),
    "Private key material": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}

INSECURE_PATTERNS = {
    "Dynamic evaluation with eval": (re.compile(r"\beval\s*\("), "High"),
    "Dynamic execution with exec": (re.compile(r"\bexec\s*\("), "High"),
    "Shell execution enabled": (re.compile(r"shell\s*=\s*True"), "High"),
    "Debug mode enabled": (re.compile(r"debug\s*=\s*True"), "Medium"),
}

RISKY_PACKAGES = {
    "django": ((2, 2), "High"),
    "flask": ((2, 0), "Medium"),
    "requests": ((2, 20), "Medium"),
    "pyyaml": ((5, 4), "High"),
    "urllib3": ((1, 26), "Medium"),
}

SCAN_CATEGORIES = ["Secure Coding", "Dependency Scan", "Authentication", "Authorization", "API Security", "Vulnerability Scan"]
ASSESSED_CATEGORIES = {"Secure Coding", "Dependency Scan", "Vulnerability Scan"}


def _safe_extract(zip_path, destination):
    destination = Path(destination).resolve()
    with zipfile.ZipFile(zip_path) as archive:
        members = archive.infolist()
        if len(members) > MAX_ARCHIVE_FILES:
            raise ValueError(f"ZIP contains too many entries; the limit is {MAX_ARCHIVE_FILES}.")
        if sum(member.file_size for member in members) > MAX_UNCOMPRESSED_BYTES:
            raise ValueError("ZIP expands beyond the 100 MB safety limit.")

        for member in members:
            relative = PurePosixPath(member.filename.replace("\\", "/"))
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("ZIP file contains unsafe paths.")
            if stat.S_ISLNK(member.external_attr >> 16):
                raise ValueError("ZIP file contains symbolic links, which are not allowed.")
            target = (destination / Path(*relative.parts)).resolve()
            try:
                target.relative_to(destination)
            except ValueError as exc:
                raise ValueError("ZIP file contains unsafe paths.") from exc

        archive.extractall(destination)


def _version_tuple(version):
    parts = re.findall(r"\d+", version)
    return tuple(int(part) for part in parts[:3]) if parts else (0,)


def _text_files(root):
    for path in Path(root).rglob("*"):
        if not path.is_file() or any(part in IGNORED_DIRECTORIES for part in path.parts):
            continue
        if path.stat().st_size > MAX_SOURCE_BYTES:
            continue
        if path.suffix.lower() in TEXT_EXTENSIONS or path.name.lower() in {"requirements.txt", ".env"}:
            yield path


def _line_number(content, offset):
    return content.count("\n", 0, offset) + 1


def _finding(category, title, severity, location, evidence, explanation, recommendation):
    return {
        "category": category,
        "title": title,
        "severity": severity,
        "location": location,
        "evidence": evidence,
        "explanation": explanation,
        "recommendation": recommendation,
    }


def scan_project(zip_file, upload_dir, extracted_dir):
    filename = secure_filename(zip_file.filename or "project.zip")
    if not filename.lower().endswith(".zip"):
        raise ValueError("Please upload a valid ZIP file.")

    upload_dir = Path(upload_dir)
    extracted_dir = Path(extracted_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    extracted_dir.mkdir(parents=True, exist_ok=True)
    token = str(uuid.uuid4())
    upload_path = upload_dir / f"{token}_{filename}"
    extract_path = extracted_dir / token
    extract_path.mkdir(parents=True, exist_ok=True)
    zip_file.save(upload_path)

    try:
        _safe_extract(upload_path, extract_path)
    except (zipfile.BadZipFile, ValueError) as exc:
        shutil.rmtree(extract_path, ignore_errors=True)
        upload_path.unlink(missing_ok=True)
        if isinstance(exc, ValueError):
            raise
        raise ValueError("The uploaded file is not a readable ZIP archive.") from exc

    findings = []
    seen = set()
    scanned_files = 0

    for path in _text_files(extract_path):
        scanned_files += 1
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        relative = str(path.relative_to(extract_path))

        for title, pattern in SECRET_PATTERNS.items():
            match = pattern.search(content)
            if match:
                line = _line_number(content, match.start())
                key = (title, relative, line)
                if key not in seen:
                    seen.add(key)
                    findings.append(_finding(
                        "Secure Coding", title, "Critical" if "Private key" in title else "High", relative,
                        f"Rule matched at line {line}; the secret value was intentionally redacted.",
                        "Credential-like material appears to be embedded in source code.",
                        "Remove the value from source control, rotate it, and load it from an environment variable or secret manager.",
                    ))

        for title, (pattern, severity) in INSECURE_PATTERNS.items():
            match = pattern.search(content)
            if match:
                line = _line_number(content, match.start())
                findings.append(_finding(
                    "Vulnerability Scan", title, severity, relative, f"Pattern matched at line {line}.",
                    "This construct can enable unsafe runtime behavior when influenced by untrusted input.",
                    "Replace the construct with a constrained API and add tests for untrusted input.",
                ))

        todo_match = re.search(r"(?im)^.*\b(?:TODO|FIXME)\b.*$", content)
        if todo_match:
            line = _line_number(content, todo_match.start())
            findings.append(_finding(
                "Secure Coding", "Unresolved TODO/FIXME comments", "Low", relative, f"Release note remains at line {line}.",
                "Unresolved implementation notes may represent unfinished validation or security work.",
                "Review release-blocking comments and convert remaining work into tracked issues.",
            ))

    for requirements in extract_path.rglob("requirements.txt"):
        content = requirements.read_text(encoding="utf-8", errors="ignore")
        for line_number, line in enumerate(content.splitlines(), start=1):
            match = re.match(r"([A-Za-z0-9_.-]+)==([0-9][A-Za-z0-9_.-]*)", line.strip())
            if not match:
                continue
            package, version = match.groups()
            rule = RISKY_PACKAGES.get(package.lower())
            if rule and _version_tuple(version) < rule[0]:
                findings.append(_finding(
                    "Dependency Scan", f"Outdated dependency: {package} {version}", rule[1],
                    str(requirements.relative_to(extract_path)), f"Pinned at line {line_number}; policy minimum is {'.'.join(map(str, rule[0]))}.",
                    "The dependency is older than this validator's baseline policy.",
                    f"Upgrade {package} to a supported version and run its test suite before release.",
                ))

    if scanned_files == 0:
        findings.append(_finding(
            "Secure Coding", "No readable source files found", "Low", filename, "No supported text files were discovered.",
            "The archive did not contain source files this ruleset can inspect.",
            "Upload a ZIP containing source code and dependency manifests.",
        ))

    score = calculate_score(findings)
    return {
        "scan_name": Path(filename).stem,
        "scan_type": "Project Scan",
        "score": score,
        "status": status_from_score(score),
        "findings": findings,
        "checks": summarize_checks(findings, SCAN_CATEGORIES, ASSESSED_CATEGORIES),
        "metadata": {"files_scanned": scanned_files},
    }
