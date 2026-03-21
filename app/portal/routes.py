"""
Portal Blueprint.
Handles the core learning management features: courses, enrollments, dashboard, and grades.
"""
from __future__ import annotations

from flask import jsonify, request
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Course, Enrollment, Grade
from app.portal import portal_bp


@portal_bp.get("/api/dashboard")
@login_required
def dashboard():
    """Retrieves a summary of the student's enrolled courses and recent grades."""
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

    return jsonify({
        "courses": [{"id": c.id, "code": c.code, "name": c.name} for c in courses],
        "recent_grades": [
            {"course_code": c.code, "course_name": c.name, "score": g.score, "grade": g.letter_grade}
            for c, g in recent_grade_rows
        ]
    })


@portal_bp.get("/api/courses")
@login_required
def courses():
    """Returns the full catalog of courses and indicates which ones the user is enrolled in."""
    all_courses = db.session.execute(db.select(Course).order_by(Course.code.asc())).scalars().all()
    enrolled_ids = set(
        db.session.execute(db.select(Enrollment.course_id).where(Enrollment.user_id == current_user.id)).scalars().all()
    )
    
    return jsonify({
        "courses": [
            {"id": c.id, "code": c.code, "name": c.name, "description": c.description, "enrolled": c.id in enrolled_ids}
            for c in all_courses
        ]
    })


@portal_bp.post("/api/courses/<int:course_id>/enroll")
@login_required
def enroll(course_id: int):
    """Enrolls the current user in the specified course if they are not already enrolled."""
    existing = db.session.execute(
        db.select(Enrollment).where(Enrollment.user_id == current_user.id, Enrollment.course_id == course_id)
    ).scalar_one_or_none()
    
    if existing:
        return jsonify({"message": "You are already enrolled in that course.", "status": "info"})

    enrollment = Enrollment(user_id=current_user.id, course_id=course_id)
    db.session.add(enrollment)
    db.session.commit()
    return jsonify({"message": "Enrolled successfully.", "status": "success"})


@portal_bp.post("/api/courses/<int:course_id>/unenroll")
@login_required
def unenroll(course_id: int):
    """Removes the current user's enrollment record from the specified course."""
    enrollment = db.session.execute(
        db.select(Enrollment).where(Enrollment.user_id == current_user.id, Enrollment.course_id == course_id)
    ).scalar_one_or_none()
    
    if not enrollment:
        return jsonify({"message": "You are not enrolled in that course.", "status": "info"})

    db.session.delete(enrollment)
    db.session.commit()
    return jsonify({"message": "Unenrolled.", "status": "warning"})


@portal_bp.get("/api/grades")
@login_required
def grades():
    """Returns all grades for the courses the active user is currently enrolled in."""
    course_rows = db.session.execute(
        db.select(Course, Grade)
        .join(Enrollment, Enrollment.course_id == Course.id)
        .outerjoin(Grade, (Grade.course_id == Course.id) & (Grade.user_id == current_user.id))
        .where(Enrollment.user_id == current_user.id)
        .order_by(Course.code.asc())
    ).all()
    
    return jsonify({
        "grades": [
            {
                "course_id": c.id, 
                "course_code": c.code, 
                "course_name": c.name, 
                "score": g.score if g else None, 
                "grade": g.letter_grade if g else "N/A"
            }
            for c, g in course_rows
        ]
    })
