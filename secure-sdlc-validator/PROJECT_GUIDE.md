# Secure SDLC Validator - Simple Project Guide

## What does this project do?

Secure SDLC Validator helps developers find basic security problems before releasing a project.

Think of it as a security checklist that runs before deployment. It does not automatically prove that an application is completely secure, but it highlights common risks that should be reviewed or fixed.

The platform can scan two types of targets:

1. A project uploaded as a ZIP file
2. An API endpoint entered as a URL

## Project ZIP scan

When a ZIP file is uploaded, the platform safely extracts it and looks for common problems such as:

- Passwords, API keys, tokens, or secrets written directly in source code
- Private key material
- Risky code such as `eval()`, `exec()`, `shell=True`, or `debug=True`
- Unresolved `TODO` and `FIXME` comments
- Old Python dependencies listed in `requirements.txt`

The ZIP safety checks also reject dangerous archive paths, symbolic links, oversized files, and unusually large archives.

## API scan

When an API URL is entered, the platform sends a safe GET request and checks:

- Whether HTTPS is being used
- The HTTP response status
- Missing security headers
- Server technology disclosure
- Unsafe redirects
- Private or local network targets, which are blocked by default

## What happens during a scan?

The normal workflow is:

```text
User submits target
        |
        v
Scanner runs security rules
        |
        v
Score and status are calculated
        |
        v
Project, scan, findings, and checks are saved
        |
        v
Report and recommendations are displayed
```

All related database writes happen in one transaction. If saving any part fails, the incomplete scan is rolled back instead of leaving partial data.

## Understanding the score

Every scan starts at 100 points.

- Critical issue: minus 25 points
- High issue: minus 15 points
- Medium issue: minus 10 points
- Low issue: minus 5 points

The final status is:

- **Passed:** score of 80 to 100
- **Warning:** score of 50 to 79
- **Failed:** score below 50

## Understanding Skipped checks

A check is marked **Skipped** when the supplied target does not provide enough information to test it.

For example, an API response cannot prove that the source code follows secure coding practices. The platform reports this as Skipped instead of incorrectly reporting Passed.

## What information is saved?

The SQLite database is located at:

```text
instance/secure_sdlc.db
```

It stores:

- `users`: local login accounts and hashed passwords
- `projects`: project names, types, and targets
- `scans`: scores, statuses, dates, and severity totals
- `findings`: individual security issues and recommendations
- `scan_checks`: checkpoint results and evidence

Other files are stored in:

```text
uploads/                 Uploaded ZIP files
extracted/               Extracted project files
app/static/reports/      Generated HTML reports
```

Everything is stored locally. Scan data is not uploaded to a cloud service.

## Main project layers

```text
Routes       Receive browser requests
Services     Control business workflows
Scanners     Run security rules
Models       Validate application data
Repositories Read and write SQLite data
Templates    Display pages and reports
```

Keeping these responsibilities separate makes the project easier to test, maintain, and extend.

## What is the final outcome?

After a scan, the user receives:

- A security score out of 100
- A Passed, Warning, or Failed decision
- Security findings ordered by severity
- Evidence explaining why each issue was reported
- Recommendations explaining how to fix the issue
- A downloadable HTML report
- Scan history for future comparison

## Important limitation

This project is a rule-based security validation platform. It should support, not replace:

- Professional static application security testing
- Dynamic application security testing
- Software composition analysis
- Penetration testing
- Threat modeling
- Manual security review

Its main strengths are that it is local, explainable, easy to demonstrate, and designed so more scanner integrations can be added later.
