"""
Module for global Flask extensions. These singletons are instantiated here
so they can be safely imported by blueprints and initialized later by the app factory.
"""
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
