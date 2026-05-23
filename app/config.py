"""
Application configuration classes.

Each class corresponds to a deployment environment.  The ``config``
dictionary at the bottom maps environment names to their class.
"""

import os
from dotenv import load_dotenv

# Load .env file variables into the process environment
load_dotenv()


class Config:
    """Base configuration shared by all environments."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "static/uploads")


class DevelopmentConfig(Config):
    """Local development settings."""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///flake.db"


class ProductionConfig(Config):
    """Production settings – requires DATABASE_URI env var."""

    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URI", "sqlite:///flake.db"
    )


class TestingConfig(Config):
    """Unit / integration test settings."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///test.db"


# Environment-name → config class mapping
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
