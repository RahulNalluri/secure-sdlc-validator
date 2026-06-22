from datetime import datetime

import hmac
import secrets

from flask import Flask, abort, redirect, render_template, request, session, url_for

from app.config import Config
from app.repositories.database import init_database
from app.repositories.user_repository import ensure_default_admin
from app.scanner.scoring import decision_from_score


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    register_filters(app)
    register_template_helpers(app)
    register_error_handlers(app)
    register_blueprints(app)

    with app.app_context():
        ensure_runtime_directories(app)
        init_database(app.config["DATABASE_PATH"])
        ensure_default_admin(app.config["ADMIN_EMAIL"], app.config["ADMIN_PASSWORD"])

    return app


def register_blueprints(app):
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.reports import reports_bp
    from app.routes.scans import scans_bp
    from app.routes.projects import projects_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(scans_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(projects_bp)


def register_filters(app):
    @app.template_filter("format_date")
    def format_date(value, short=False):
        if not value:
            return ""

        if isinstance(value, datetime):
            date_value = value
        else:
            date_value = datetime.fromisoformat(str(value))

        return date_value.strftime("%d %b") if short else date_value.strftime("%b %d, %Y %I:%M %p")


def register_template_helpers(app):
    @app.context_processor
    def inject_helpers():
        token = session.setdefault("csrf_token", secrets.token_urlsafe(32))
        return {
            "decision_from_score": decision_from_score,
            "csrf_token": token,
            "max_upload_mb": app.config["MAX_UPLOAD_MB"],
        }

    @app.before_request
    def protect_requests():
        if request.method == "POST":
            expected = session.get("csrf_token", "")
            supplied = request.form.get("csrf_token", "")
            if not expected or not hmac.compare_digest(expected, supplied):
                abort(400, description="Invalid or missing CSRF token.")

        public_endpoints = {"auth.login", "static"}
        if request.endpoint and request.endpoint not in public_endpoints and not session.get("user_id"):
            return redirect(url_for("auth.login"))


def ensure_runtime_directories(app):
    for key in ("UPLOAD_DIR", "EXTRACTED_DIR", "REPORT_DIR", "INSTANCE_DIR"):
        app.config[key].mkdir(parents=True, exist_ok=True)


def register_error_handlers(app):
    messages = {
        400: "The request was invalid or expired. Please return to the form and try again.",
        404: "The requested page or scan could not be found.",
        413: f"The uploaded ZIP exceeds the {app.config['MAX_UPLOAD_MB']} MB request limit.",
        500: "The request could not be completed because of an internal error.",
    }
    for status_code in (400, 404, 413, 500):
        app.register_error_handler(
            status_code,
            lambda error, code=status_code: (render_template("error.html", code=code, message=messages[code]), code),
        )
