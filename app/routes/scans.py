from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from app.repositories.scan_repository import list_scan_summaries
from app.scanner.api_scanner import scan_api
from app.scanner.project_scanner import scan_project
from app.services.scan_service import get_full_scan, save_scan_result


scans_bp = Blueprint("scans", __name__)


@scans_bp.route("/new-scan", methods=["GET", "POST"])
def new_scan():
    if request.method == "POST":
        try:
            scan_type = request.form.get("scan_type")

            if scan_type == "project":
                scanner_result, target = handle_project_scan_request()

            elif scan_type == "api":
                scanner_result, target = handle_api_scan_request()

            else:
                raise ValueError("Choose a valid scan type.")

            full_scan = save_scan_result(scanner_result, target)
            session["pending_scan_id"] = full_scan["id"]

            return redirect(url_for("scans.scanning", scan_id=full_scan["id"]))

        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("new_scan.html")


def handle_project_scan_request():
    upload = request.files.get("project_zip")

    if not upload or upload.filename == "":
        raise ValueError("Choose a project ZIP file before starting the scan.")

    scanner_result = scan_project(
        upload,
        current_app.config["UPLOAD_DIR"],
        current_app.config["EXTRACTED_DIR"],
    )

    target = upload.filename

    return scanner_result, target


def handle_api_scan_request():
    api_url = request.form.get("api_url", "").strip()

    if not api_url:
        raise ValueError("Enter an API URL before starting the scan.")

    scanner_result = scan_api(
        api_url,
        allow_private_targets=current_app.config["ALLOW_PRIVATE_API_TARGETS"],
    )

    return scanner_result, api_url


@scans_bp.route("/scanning/<int:scan_id>")
def scanning(scan_id):
    scan = get_full_scan(scan_id)

    if not scan:
        flash("Scan not found.", "warning")
        return redirect(url_for("scans.history"))

    return render_template("scanning.html", scan=scan)


@scans_bp.route("/history")
def history():
    scans = list_scan_summaries()
    return render_template("history.html", scans=scans)
