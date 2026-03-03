from __future__ import annotations

from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Course, Enrollment, Grade
from app.portal import portal_bp


@portal_bp.get("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("portal.dashboard"))
    return redirect(url_for("auth.login"))


@portal_bp.get("/dashboard")
@login_required
def dashboard():
    enrolled_course_ids = (
        db.session.execute(db.select(Enrollment.course_id).where(Enrollment.user_id == current_user.id))
        .scalars()
        .all()
    )
    courses = []
    if enrolled_course_ids:
        courses = db.session.execute(db.select(Course).where(Course.id.in_(enrolled_course_ids))).scalars().all()

    recent_grade_rows = db.session.execute(
        db.select(Course, Grade)
        .join(Grade, Grade.course_id == Course.id)
        .where(Grade.user_id == current_user.id)
        .order_by(Grade.updated_at.desc())
        .limit(5)
    ).all()

    return render_template("portal/dashboard.html", courses=courses, recent_grade_rows=recent_grade_rows)


@portal_bp.get("/courses")
@login_required
def courses():
    all_courses = db.session.execute(db.select(Course).order_by(Course.code.asc())).scalars().all()
    enrolled_ids = set(
        db.session.execute(db.select(Enrollment.course_id).where(Enrollment.user_id == current_user.id)).scalars().all()
    )
    return render_template("portal/courses.html", courses=all_courses, enrolled_ids=enrolled_ids)


@portal_bp.post("/courses/<int:course_id>/enroll")
@login_required
def enroll(course_id: int):
    existing = db.session.execute(
        db.select(Enrollment).where(Enrollment.user_id == current_user.id, Enrollment.course_id == course_id)
    ).scalar_one_or_none()
    if existing:
        flash("You are already enrolled in that course.", "info")
        return redirect(url_for("portal.courses"))

    enrollment = Enrollment(user_id=current_user.id, course_id=course_id)
    db.session.add(enrollment)
    db.session.commit()
    flash("Enrolled successfully.", "success")
    return redirect(url_for("portal.courses"))


@portal_bp.post("/courses/<int:course_id>/unenroll")
@login_required
def unenroll(course_id: int):
    enrollment = db.session.execute(
        db.select(Enrollment).where(Enrollment.user_id == current_user.id, Enrollment.course_id == course_id)
    ).scalar_one_or_none()
    if not enrollment:
        flash("You are not enrolled in that course.", "info")
        return redirect(url_for("portal.courses"))

    db.session.delete(enrollment)
    db.session.commit()
    flash("Unenrolled.", "warning")
    return redirect(url_for("portal.courses"))


@portal_bp.get("/grades")
@login_required
def grades():
    course_rows = db.session.execute(
        db.select(Course, Grade)
        .join(Enrollment, Enrollment.course_id == Course.id)
        .outerjoin(Grade, (Grade.course_id == Course.id) & (Grade.user_id == current_user.id))
        .where(Enrollment.user_id == current_user.id)
        .order_by(Course.code.asc())
    ).all()
    return render_template("portal/grades.html", course_rows=course_rows)
