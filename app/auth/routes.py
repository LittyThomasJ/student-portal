from __future__ import annotations

from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from app.auth import auth_bp
from app.extensions import db
from app.forms import LoginForm, RegisterForm
from app.models import User


@auth_bp.get("/register")
@auth_bp.post("/register")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("portal.dashboard"))

    form = RegisterForm()
    if form.validate_on_submit():
        existing = db.session.execute(db.select(User).where(User.email == form.email.data)).scalar_one_or_none()
        if existing:
            flash("Email is already registered.", "danger")
            return render_template("auth/register.html", form=form)

        user = User(name=form.name.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash("Welcome! Your account has been created.", "success")
        return redirect(url_for("portal.dashboard"))

    return render_template("auth/register.html", form=form)


@auth_bp.get("/login")
@auth_bp.post("/login")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("portal.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.execute(db.select(User).where(User.email == form.email.data)).scalar_one_or_none()
        if not user or not user.check_password(form.password.data):
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", form=form)

        login_user(user)
        flash("Signed in successfully.", "success")
        next_url = request.args.get("next")
        return redirect(next_url or url_for("portal.dashboard"))

    return render_template("auth/login.html", form=form)


@auth_bp.post("/logout")
def logout():
    logout_user()
    flash("Signed out.", "info")
    return redirect(url_for("auth.login"))
