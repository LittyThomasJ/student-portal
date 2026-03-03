from __future__ import annotations

import click
from flask import Flask

from app.extensions import db
from app.models import Course


def register_cli(app: Flask) -> None:
    @app.cli.command("seed")
    def seed():
        """Seed the database with sample courses."""
        courses = [
            ("CS101", "Intro to Computer Science", "Foundations of programming and problem-solving."),
            ("MATH201", "Calculus I", "Limits, derivatives, and integrals with applications."),
            ("ENG150", "Academic Writing", "Structure, clarity, and research-based writing."),
            ("HIST210", "World History", "Major global events and historical thinking skills."),
        ]

        created = 0
        for code, title, description in courses:
            existing = db.session.execute(db.select(Course).where(Course.code == code)).scalar_one_or_none()
            if existing:
                continue
            db.session.add(Course(code=code, title=title, description=description))
            created += 1

        db.session.commit()
        click.echo(f"Seed complete. Added {created} course(s).")
