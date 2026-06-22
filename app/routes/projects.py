from flask import Blueprint, abort, render_template

from app.repositories.project_repository import get_project_by_id, list_projects
from app.repositories.scan_repository import list_scans_by_project


projects_bp = Blueprint("projects", __name__, url_prefix="/projects")


@projects_bp.route("")
def index():
    return render_template("projects.html", projects=list_projects())


@projects_bp.route("/<int:project_id>")
def detail(project_id):
    project = get_project_by_id(project_id)
    if not project:
        abort(404)
    return render_template("project_detail.html", project=project, scans=list_scans_by_project(project_id))
