from flask import Blueprint, current_app, flash, redirect, render_template, send_from_directory, url_for

from app.repositories.scan_repository import update_report_file
from app.reports.generator import generate_report
from app.services.scan_service import get_full_scan


reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/report/<int:scan_id>")
def report(scan_id):
    scan = get_full_scan(scan_id)

    if not scan:
        flash("Scan not found.", "warning")
        return redirect(url_for("scans.history"))

    return render_template("report.html", scan=scan)


@reports_bp.route("/report/<int:scan_id>/details")
def detailed_report(scan_id):
    scan = get_full_scan(scan_id)

    if not scan:
        flash("Scan not found.", "warning")
        return redirect(url_for("scans.history"))

    categories = [
        "Secure Coding",
        "Dependency Scan",
        "Authentication",
        "Authorization",
        "API Security",
        "Vulnerability Scan",
    ]

    grouped = {
        category: [
            item for item in scan["findings"]
            if item["category"] == category
        ]
        for category in categories
    }

    return render_template(
        "detailed_report.html",
        scan=scan,
        categories=categories,
        grouped=grouped,
    )


@reports_bp.route("/download/<int:scan_id>")
def download_report(scan_id):
    scan = get_full_scan(scan_id)

    if not scan:
        flash("Scan not found.", "warning")
        return redirect(url_for("scans.history"))

    report_file = scan.get("report_file")

    if not report_file:
        report_file = generate_report(scan_id, current_app.config["REPORT_DIR"])
        update_report_file(scan_id, report_file)
        scan["report_file"] = report_file

    return send_from_directory(
        current_app.config["REPORT_DIR"],
        report_file,
        as_attachment=True,
    )