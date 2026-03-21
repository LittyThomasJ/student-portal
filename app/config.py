from __future__ import annotations

import os

from sqlalchemy.pool import StaticPool


class BaseConfig:
    """
    Base configuration class. Features settings used across environments.
    Values can be overridden using environment variables.
    """
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///student_portal.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig(BaseConfig):
    """
    Configuration overrides specifically for testing.
    Uses an in-memory SQLite database and disables CSRF.
    """
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {"check_same_thread": False},
        "poolclass": StaticPool,
    }
