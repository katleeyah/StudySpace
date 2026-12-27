
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from app import db
from app.models import User


auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Your passwords do not match.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Your password must contain at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()

        if existing_user:
            flash("That username or email is already registered.", "error")
            return redirect(url_for("auth.register"))

        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )

        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)

        flash("Your StudySpace account has been created!", "success")

        return redirect(url_for("landing"))

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash("Welcome back!", "success")
            return redirect(url_for("landing"))

        flash("Incorrect email or password.", "error")

    return render_template("login.html")


@auth.route("/settings/profile", methods=["GET", "POST"])
@login_required
def profile_settings():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not username or not email:
            flash("Username and email are required.", "error")
            return render_template("settings_profile.html")

        existing_user = User.query.filter(
            User.id != current_user.id,
            (User.username == username) | (User.email == email)
        ).first()

        if existing_user:
            flash("That username or email is already being used.", "error")
            return render_template("settings_profile.html")

        current_user.username = username
        current_user.email = email

        db.session.commit()

        flash("Your profile has been updated successfully!", "success")

        return redirect(url_for("auth.profile_settings"))

    return render_template("settings_profile.html")


@auth.route("/settings/password", methods=["POST"])
@login_required
def change_password():

    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not current_password or not new_password or not confirm_password:
        flash("Please fill in all password fields.", "error")
        return redirect(url_for("auth.profile_settings"))

    if not check_password_hash(current_user.password_hash, current_password):
        flash("Your current password is incorrect.", "error")
        return redirect(url_for("auth.profile_settings"))

    if len(new_password) < 8:
        flash("Your new password must contain at least 8 characters.", "error")
        return redirect(url_for("auth.profile_settings"))

    if new_password != confirm_password:
        flash("Your new passwords do not match.", "error")
        return redirect(url_for("auth.profile_settings"))

    if check_password_hash(current_user.password_hash, new_password):
        flash("Your new password must be different from your current password.", "error")
        return redirect(url_for("auth.profile_settings"))

    current_user.password_hash = generate_password_hash(new_password)

    db.session.commit()

    flash("Your password has been changed successfully!", "success")

    return redirect(url_for("auth.profile_settings"))


@auth.route("/settings/preferences", methods=["POST"])
@login_required
def update_preferences():

    theme = request.form.get("theme", "").strip().lower()

    if theme not in ["light", "dark"]:
        flash("Please select a valid theme.", "error")
        return redirect(url_for("auth.profile_settings"))

    current_user.theme = theme

    current_user.notifications_enabled = (
        request.form.get("notifications_enabled") == "on"
    )

    current_user.reminders_enabled = (
        request.form.get("reminders_enabled") == "on"
    )

    db.session.commit()

    flash("Your account preferences have been saved!", "success")

    return redirect(url_for("auth.profile_settings"))


@auth.route("/logout")
@login_required
def logout():

    logout_user()

    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))
