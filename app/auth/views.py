from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from app.auth.models import User
import app.db.db_logic as db_logic

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = db_logic.get_user_by_username(username)
        if user and user[2] == password:  # user = (id, user_name, password)
            user_obj = User(user[0], user[1], user[2])
            login_user(user_obj)
            flash("Logged in successfully!", "success")
            return redirect(url_for("survey.index"))
        else:
            flash("Invalid credentials", "error")

    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db_logic.create_user(username, password)
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully!", "success")
    return redirect(url_for("auth.login"))
