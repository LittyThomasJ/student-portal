"""
Main application module for the Student Portal API.
This package handles the creation and configuration of the Flask application using the factory pattern.
"""
from __future__ import annotations

import os

from flask import Flask

from app.config import BaseConfig
from app.extensions import db, login_manager
from flask_cors import CORS


def create_app(config_object: type[BaseConfig] | None = None) -> Flask:
    """
    Application factory to create and configure the Flask application instance.
    Initializes database, extensions, Cross-Origin Resource Sharing (CORS), and registers functional blueprints.
    """
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(config_object or BaseConfig)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    CORS(app, supports_credentials=True)

    login_manager.login_view = "auth.login"

    from app.auth import auth_bp
    from app.portal import portal_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(portal_bp)

    with app.app_context():
        from app import models  # noqa: F401

        db.create_all()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    from app.cli import register_cli

    register_cli(app)

    return app
