# Secure SDLC Validator

A local, explainable pre-deployment validation platform for source archives and API endpoints. It normalizes projects, scans, findings, and checkpoint results in SQLite and produces downloadable HTML evidence reports.

## What it validates

- Project ZIP safety: traversal, symlinks, entry count, expanded size, and source-file size limits
- Source rules: hardcoded literal credentials, private keys, `eval`, `exec`, `shell=True`, `debug=True`, and release TODO/FIXME comments
- Dependency policy: pinned Python packages compared with a local baseline
- API rules: HTTPS, response status, common security headers, and server disclosure
- API request safety: credential-bearing URLs, private targets, and redirect targets are blocked by default

Controls that cannot be inferred from the supplied evidence are marked **Skipped**, not Passed.

## Run locally

```powershell
cd "D:\projects\Secure SDLC Validation Platform\secure-sdlc-validator"
.\.venv\Scripts\Activate.ps1
python run.py
```

Open the URL printed in the terminal. The default account is:

```text
admin@example.com
admin123
```

The default ZIP request limit is 100 MB. Override it with `MAX_UPLOAD_MB`; extracted content is still limited by the scanner's archive safety policy.

For non-demo use, set values based on `.env.example` in the shell environment before starting the app.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The tests cover login and CSRF protection, protected routes, normalized persistence, report download, private API target blocking, and malicious ZIP traversal rejection.

## Architecture

```text
app/
  models/          Validated domain objects
  repositories/    SQLite persistence and joined read models
  services/        Transactional workflows and dashboard logic
  scanner/         Project/API rules and scoring
  routes/          Flask blueprints
  reports/         Portable report generation
  templates/       Page-specific HTML
  static/css/      Base, layout, component, and page styles
  static/js/       Navigation, charts, scan progress, and filters
```

## Honest scope

This is a strong local rules engine and workflow platform, not a replacement for SAST, DAST, software composition analysis, penetration testing, or threat modeling. Its advantage is transparent results and a clean extension architecture. Specialist tools can be integrated later as additional scanner adapters.
