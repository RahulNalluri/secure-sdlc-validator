from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.repositories.user_repository import authenticate


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard.dashboard"))
    if request.method == "POST":
        user = authenticate(request.form.get("email", ""), request.form.get("password", ""))
        if not user:
            flash("Invalid email or password.", "danger")
            return render_template("login.html"), 401
        session.clear()
        session["user_id"] = user.id
        session["display_name"] = user.display_name
        session["role"] = user.role
        return redirect(url_for("dashboard.dashboard"))
    return render_template("login.html")


@auth_bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
