import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file
load_dotenv(BASE_DIR / '.env')


def normalize_database_url(url: Optional[str]) -> Optional[str]:
    """
    Normalize database connection URLs for SQLAlchemy compatibility with psycopg2.
    - Replaces deprecated 'postgres://' dialect with 'postgresql+psycopg2://'
    - Replaces unqualified 'postgresql://' dialect with 'postgresql+psycopg2://'
    - Preserves already driver-qualified URLs (e.g. 'postgresql+psycopg2://', 'sqlite:///')
    - Safely returns None for empty or missing inputs
    """
    if not url:
        return None
    url = str(url).strip()
    if not url:
        return None
    if url.startswith('postgres://'):
        return url.replace('postgres://', 'postgresql+psycopg2://', 1)
    if url.startswith('postgresql://'):
        return url.replace('postgresql://', 'postgresql+psycopg2://', 1)
    return url


class Config:
    """Base configuration class with sensible secure defaults."""
    # SQLite instance path
    INSTANCE_DIR = BASE_DIR / 'instance'
    INSTANCE_DIR.mkdir(exist_ok=True)

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload settings
    UPLOAD_FOLDER = BASE_DIR / 'app' / 'static' / 'images' / 'uploads'
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 5 * 1024 * 1024))  # 5MB
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}

    # Cookie security defaults across all environments
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = 'Lax'


class DevelopmentConfig(Config):
    """Development configuration using local SQLite and development-only secret."""
    DEBUG = True
    TESTING = False

    # Development-only fallback secret key if not set in .env
    SECRET_KEY = os.environ.get('SECRET_KEY', 'cravecart-dev-secret-key-3918402')

    # SQLite default database for local development
    SQLALCHEMY_DATABASE_URI = normalize_database_url(
        os.environ.get(
            'DATABASE_URL',
            f"sqlite:///{Config.INSTANCE_DIR / 'cravecart.db'}"
        )
    )

    # In local HTTP development, secure cookies must be False so browsers store cookies
    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_SECURE = False


class TestingConfig(Config):
    """Testing configuration with in-memory SQLite and CSRF disabled."""
    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'test-secret-key'
    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_SECURE = False


class ProductionConfig(Config):
    """Production configuration requiring environment secrets and PostgreSQL."""
    DEBUG = False
    TESTING = False

    # Production values must be provided strictly via environment variables
    SECRET_KEY = None
    SQLALCHEMY_DATABASE_URI = None

    # Production Cookie Security (HTTPS only)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    REMEMBER_COOKIE_SECURE = True
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = 'Lax'


config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'prod': ProductionConfig,
    'dev': DevelopmentConfig,
    'test': TestingConfig,
    'default': DevelopmentConfig,
}
