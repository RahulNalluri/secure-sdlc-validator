from flask import Blueprint, render_template

from app.repositories.scan_repository import list_scan_summaries
from app.services.dashboard_service import get_dashboard_summary


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
def dashboard():
    summary = get_dashboard_summary()
    recent_scans = list_scan_summaries(limit=5)

    stats = {
        "total": summary["total_scans"],
        "passed": summary["passed_scans"],
        "warnings": summary["warning_scans"],
        "failed": summary["failed_scans"],
        "trend_labels": summary["trend_labels"],
        "trend_scores": summary["trend_scores"],
        "open_findings": summary["open_findings"],
        "critical_findings": summary["critical_findings"],
        "high_findings": summary["high_findings"],
    }

    return render_template(
        "dashboard.html",
        stats=stats,
        scans=recent_scans,
    )


@dashboard_bp.route("/settings")
def settings():
    from flask import current_app

    return render_template(
        "settings.html",
        allow_private_targets=current_app.config["ALLOW_PRIVATE_API_TARGETS"],
        upload_limit_mb=current_app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024),
    )
