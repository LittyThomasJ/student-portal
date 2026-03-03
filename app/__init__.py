from __future__ import annotations

import os

from flask import Flask

from app.config import BaseConfig
from app.extensions import csrf, db, login_manager


def create_app(config_object: type[BaseConfig] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(config_object or BaseConfig)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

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
