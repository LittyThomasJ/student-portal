"""
Database models for the Student Portal.
Defines the schema and ORM mappings for Users, Courses, Enrollments, and Grades.
"""
from __future__ import annotations

from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db, login_manager


class Enrollment(db.Model):
    """
    Represents a student's enrollment in a specific course.
    Acts as an association table linking Users and Courses.
    """
    __tablename__ = "enrollments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (db.UniqueConstraint("user_id", "course_id", name="uq_user_course"),)


class Grade(db.Model):
    """
    Stores academic grades for a student in a specific course.
    Links a User to a Course with a numerical score and letter grade.
    """
    __tablename__ = "grades"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    score = db.Column(db.Float, nullable=True)
    letter = db.Column(db.String(2), nullable=True)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (db.UniqueConstraint("user_id", "course_id", name="uq_grade_user_course"),)


class User(UserMixin, db.Model):
    """
    Represents an authenticated user (student) in the system.
    Stores credentials and provides password hashing and verification.
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    enrollments = db.relationship("Enrollment", backref="user", cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Course(db.Model):
    """
    Represents an academic course offered in the portal catalog.
    """
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)

    enrollments = db.relationship("Enrollment", backref="course", cascade="all, delete-orphan")


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))
