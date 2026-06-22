# Secure SDLC Validator

Secure SDLC Validator is a local, explainable pre-deployment security validation platform for source-code archives and API endpoints. It helps developers identify common security risks before release, records the results in SQLite, and generates actionable deployment-readiness reports.

> This project is a rule-based validation platform. It complements professional SAST, DAST, software composition analysis, penetration testing, and threat modeling; it does not replace them.

## Main idea

Security checks are often performed late in development, when fixes are more expensive and releases are already under pressure. Secure SDLC Validator moves a practical set of checks closer to the developer by providing one local workflow:

```text
Submit a project ZIP or API URL
              |
              v
Run explainable security rules
              |
              v
Calculate score and release status
              |
              v
Store projects, scans, checks, and findings
              |
              v
Review or download the readiness report
```

Checks that cannot be verified from the supplied evidence are marked **Skipped**, never incorrectly reported as Passed.

## Project goals

- Detect common security mistakes before deployment.
- Produce findings with evidence, severity, explanation, and remediation guidance.
- Keep scans and uploaded data local by default.
- Make every rule and scoring decision understandable.
- Provide a clean architecture for adding specialist scanners and CI/CD integrations later.
- Protect the scanner itself from unsafe ZIP archives, request forgery, and partial database writes.

## Features

### Project ZIP scanning

- Safe extraction with path-traversal and symbolic-link protection
- Archive entry-count, upload-size, expanded-size, and source-file limits
- Hardcoded password, API key, token, secret, and private-key detection
- Detection of `eval()`, `exec()`, `shell=True`, and `debug=True`
- Detection of unresolved `TODO` and `FIXME` comments
- Local dependency-baseline checks for pinned Python packages
- Redacted evidence so detected secret values are not copied into reports

### API endpoint scanning

- HTTPS and response-status validation
- Common security-header checks
- Server technology-disclosure detection
- Redirect validation with a fixed redirect limit
- Credential-bearing URL rejection
- Private, loopback, link-local, and reserved targets blocked by default

### Platform capabilities

- Hashed local administrator credentials
- Session authentication and CSRF protection
- Dashboard, project inventory, scan history, settings, and detailed reports
- Normalized SQLite tables for users, projects, scans, findings, and checks
- Atomic scan persistence: failed saves are rolled back completely
- Downloadable HTML reports
- Responsive HTML/CSS/JavaScript interface
- Automated security and integration tests

## Scoring

Each scan begins at 100 points:

| Severity | Deduction |
| --- | ---: |
| Critical | 25 |
| High | 15 |
| Medium | 10 |
| Low | 5 |

Final status:

| Score | Status |
| --- | --- |
| 80-100 | Passed |
| 50-79 | Warning |
| 0-49 | Failed |

## Technology

- Python and Flask
- SQLite
- Requests
- Jinja templates
- Bootstrap 5
- Chart.js
- Lucide icons
- HTML, CSS, and JavaScript

## Clone and install

### Windows PowerShell

```powershell
git clone https://github.com/RahulNalluri/secure-sdlc-validator.git
cd secure-sdlc-validator

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### macOS or Linux

```bash
git clone https://github.com/RahulNalluri/secure-sdlc-validator.git
cd secure-sdlc-validator

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the application

```powershell
python run.py
```

Open the URL printed in the terminal, normally:

```text
http://127.0.0.1:5000
```

If that port is already occupied, the app automatically tries `5001` and `5002`.

Default local login:

```text
Email:    admin@example.com
Password: admin123
```

Change the default secret and password before sharing or deploying the application.

## Configuration

Configuration is read from environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | Local development value | Signs Flask sessions and CSRF state |
| `ADMIN_EMAIL` | `admin@example.com` | Seeded local administrator email |
| `ADMIN_PASSWORD` | `admin123` | Seeded local administrator password |
| `MAX_UPLOAD_MB` | `100` | Maximum ZIP request size |
| `ALLOW_PRIVATE_API_TARGETS` | `false` | Allows private/local API targets when explicitly enabled |

PowerShell example:

```powershell
$env:SECRET_KEY = "replace-with-a-long-random-value"
$env:ADMIN_PASSWORD = "replace-with-a-strong-password"
$env:MAX_UPLOAD_MB = "100"
python run.py
```

Private API scanning is disabled by default to reduce server-side request forgery risk. Enable it only in a trusted local environment:

```powershell
$env:ALLOW_PRIVATE_API_TARGETS = "true"
```

## Test the scanner

Upload one of the included archives from `test_samples/`:

| File | Expected result |
| --- | --- |
| `secure-project.zip` | 100/100 Passed |
| `warning-project.zip` | Approximately 65/100 Warning |
| `failed-project.zip` | 0/100 Failed |

Verify all sample archives directly:

```powershell
python test_samples\verify_samples.py
```

## Run automated tests

```powershell
python -m unittest discover -s tests -v
```

The suite covers:

- Authentication, CSRF, and protected routes
- Normalized scan persistence
- Transaction rollback on invalid findings
- Report generation and download
- Private API-target blocking
- API header and skipped-scope behavior
- Malicious ZIP path-traversal rejection

## Data storage

All application data remains local:

```text
instance/secure_sdlc.db    SQLite database
uploads/                   Uploaded ZIP files
extracted/                 Extracted project files
app/static/reports/        Generated HTML reports
```

SQLite tables:

- `users`
- `projects`
- `scans`
- `findings`
- `scan_checks`

These runtime files are excluded from Git by `.gitignore`.

## Architecture

```text
secure-sdlc-validator/
|-- run.py
|-- requirements.txt
|-- app/
|   |-- models/          Validated domain objects
|   |-- repositories/    SQLite persistence and joined read models
|   |-- services/        Transactional workflows and dashboard logic
|   |-- scanner/         Project/API rules and scoring
|   |-- routes/          Flask blueprints
|   |-- reports/         Portable report generation
|   |-- templates/       Page-specific HTML
|   `-- static/
|       |-- css/         Base, layout, component, and page styles
|       `-- js/          Navigation, charts, progress, upload, and filters
|-- tests/               Automated integration and security tests
`-- test_samples/        Passed, warning, and failed sample projects
```

Request flow:

```text
Routes -> Services -> Models/Scanners -> Repositories -> SQLite
```

## Current limitations

- Rules are intentionally local and deterministic; they do not use a live vulnerability database.
- API scans currently inspect one endpoint with a safe GET request.
- Authentication and authorization behavior cannot be proven from a basic endpoint response.
- Source scanning is pattern-based and may produce false positives or miss complex data flows.
- The project is not yet a replacement for enterprise SAST, DAST, SCA, or penetration testing.

## Planned extensions

- CI/CD pipeline integration and release policies
- Configurable rules and organization-specific baselines
- OpenAPI import and multi-endpoint API scanning
- SARIF, JSON, and PDF report formats
- Finding assignment and remediation history
- External SAST, DAST, and dependency-scanner adapters
- Role-based access control and multi-user workspaces

## Responsible use

Only scan APIs and source code that you own or are authorized to test. API scans send network requests to the target URL supplied by the user.
