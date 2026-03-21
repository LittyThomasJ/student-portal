"""
Authentication Blueprint.
Handles user registration, login, logout, and retrieving current user session data.
"""
from __future__ import annotations

from flask import jsonify, request
from flask_login import current_user, login_user, logout_user

from app.auth import auth_bp
from app.extensions import db
from app.models import User


@auth_bp.get("/api/me")
def me():
    """Returns the authenticated user's profile details if a valid session exists."""
    if current_user.is_authenticated:
        return jsonify({"user": {"id": current_user.id, "name": current_user.name, "email": current_user.email}})
    return jsonify({"user": None}), 401


@auth_bp.post("/api/register")
def register():
    """Registers a new user account, hashes their password, and logs them in automatically."""
    if current_user.is_authenticated:
        return jsonify({"message": "Already logged in"}), 400

    data = request.get_json() or {}
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"message": "Name, email, and password are required"}), 400

    existing = db.session.execute(db.select(User).where(User.email == email)).scalar_one_or_none()
    if existing:
        return jsonify({"message": "Email is already registered"}), 400

    user = User(name=name, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    login_user(user)
    return jsonify({"message": "Account created successfully", "user": {"id": user.id, "name": user.name, "email": user.email}})


@auth_bp.post("/api/login")
def login():
    """Validates user credentials and creates a secure login session."""
    if current_user.is_authenticated:
        return jsonify({"message": "Already logged in", "user": {"id": current_user.id, "name": current_user.name, "email": current_user.email}})

    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    user = db.session.execute(db.select(User).where(User.email == email)).scalar_one_or_none()
    if not user or not user.check_password(password):
        return jsonify({"message": "Invalid email or password"}), 401

    login_user(user)
    return jsonify({"message": "Signed in successfully", "user": {"id": user.id, "name": user.name, "email": user.email}})


@auth_bp.post("/api/logout")
def logout():
    """Clears the user's active login session."""
    logout_user()
    return jsonify({"message": "Signed out successfully"})
