import html
from datetime import datetime

from app.scanner.scoring import decision_from_score
from app.services.scan_service import get_full_scan


def generate_report(scan_id, report_dir):
    scan = get_full_scan(scan_id)

    if not scan:
        raise ValueError("Scan not found.")

    filename = f"scan-report-{scan_id}.html"

    rows = "\n".join(
        f"<tr>"
        f"<td>{html.escape(item['title'])}</td>"
        f"<td>{html.escape(item['severity'])}</td>"
        f"<td>{html.escape(item.get('location', ''))}</td>"
        f"<td>{html.escape(item['recommendation'])}</td>"
        f"</tr>"
        for item in scan["findings"]
    ) or "<tr><td colspan='4'>No findings detected.</td></tr>"

    content = f"""
    <!doctype html>
    <html>
    <head>
      <meta charset="utf-8">
      <title>Secure SDLC Report - {html.escape(scan.get("project_name", f"Scan {scan['id']}"))}</title>
      <style>
        body {{ font-family: Arial, sans-serif; margin: 32px; color: #17202a; }}
        h1 {{ color: #159947; }}
        .score {{ font-size: 44px; font-weight: 800; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 24px; }}
        th, td {{ border: 1px solid #d8dee9; padding: 10px; text-align: left; }}
        th {{ background: #f3f7f5; }}
      </style>
    </head>
    <body>
      <h1>Secure SDLC Validation Report</h1>
      <p><strong>Project:</strong> {html.escape(scan.get("project_name", "Unknown"))}</p>
      <p><strong>Target:</strong> {html.escape(scan.get("target", "Unknown"))}</p>
      <p><strong>Scan ID:</strong> {scan["id"]}</p>
      <p><strong>Scan Type:</strong> {html.escape(scan["scan_type"])}</p>
      <p><strong>Scan Date:</strong> {format_report_date(scan.get("started_at"))}</p>
      <p><strong>Deployment Decision:</strong> {decision_from_score(scan["score"])}</p>
      <div class="score">{scan["score"]}/100 - {html.escape(scan["status"])}</div>

      <table>
        <thead>
          <tr>
            <th>Finding</th>
            <th>Severity</th>
            <th>Location</th>
            <th>Recommendation</th>
          </tr>
        </thead>
        <tbody>{rows}</tbody>
      </table>
    </body>
    </html>
    """

    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / filename).write_text(content, encoding="utf-8")

    return filename


def format_report_date(value):
    if not value:
        return "N/A"

    if isinstance(value, datetime):
        date_value = value
    else:
        date_value = datetime.fromisoformat(str(value))

    return date_value.strftime("%b %d, %Y %I:%M %p")
