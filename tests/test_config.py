import pytest
from app import create_app
from config import normalize_database_url, DevelopmentConfig, TestingConfig, ProductionConfig


def test_normalize_database_url():
    """Verify that postgres:// and postgresql:// dialects are correctly normalized to postgresql+psycopg2://."""
    assert normalize_database_url(None) is None
    assert normalize_database_url("") is None
    assert normalize_database_url("   ") is None

    # Render / Heroku style URLs
    render_url = "postgres://cravecart_user:secret_pass@dpg-host-a.oregon-postgres.render.com/cravecart"
    expected_url = "postgresql+psycopg2://cravecart_user:secret_pass@dpg-host-a.oregon-postgres.render.com/cravecart"
    assert normalize_database_url(render_url) == expected_url

    # Standard PostgreSQL URL should become driver-qualified with psycopg2
    standard_url = "postgresql://cravecart_user:secret_pass@dpg-host-a.oregon-postgres.render.com/cravecart"
    assert normalize_database_url(standard_url) == expected_url

    # Already driver-qualified URLs should remain unchanged
    assert normalize_database_url(expected_url) == expected_url
    assert normalize_database_url("postgresql+asyncpg://user:pass@localhost/db") == "postgresql+asyncpg://user:pass@localhost/db"

    # SQLite URLs should remain unchanged
    assert normalize_database_url("sqlite:///instance/cravecart.db") == "sqlite:///instance/cravecart.db"
    assert normalize_database_url("sqlite:///:memory:") == "sqlite:///:memory:"


def test_invalid_environment_raises_error():
    """Verify that an invalid environment raises ValueError and does not silently fall back."""
    with pytest.raises(ValueError) as excinfo:
        create_app('invalid_env_name')
    assert "Invalid configuration environment 'invalid_env_name'" in str(excinfo.value)


def test_invalid_flask_env_variable_raises_error(monkeypatch):
    """Verify that invalid FLASK_ENV environment variable does not silently fall back."""
    monkeypatch.setenv('FLASK_ENV', 'unknown_staging_environment')
    with pytest.raises(ValueError) as excinfo:
        create_app()
    assert "Invalid configuration environment 'unknown_staging_environment'" in str(excinfo.value)


def test_production_missing_secret_key_fails_safely(monkeypatch):
    """Verify that production fails safely when SECRET_KEY is missing."""
    monkeypatch.delenv('SECRET_KEY', raising=False)
    monkeypatch.setenv('DATABASE_URL', 'postgresql://user:pass@localhost/db')

    with pytest.raises(ValueError) as excinfo:
        create_app('production')
    assert "SECRET_KEY environment variable is required" in str(excinfo.value)


def test_production_missing_database_url_fails_safely(monkeypatch):
    """Verify that production fails safely when DATABASE_URL is missing."""
    monkeypatch.setenv('SECRET_KEY', 'valid-production-secret-key-1234567890')
    monkeypatch.delenv('DATABASE_URL', raising=False)

    with pytest.raises(ValueError) as excinfo:
        create_app('production')
    assert "DATABASE_URL environment variable is required" in str(excinfo.value)


def test_production_valid_configuration(monkeypatch):
    """Verify that production configures PostgreSQL, DEBUG=False, and HTTPS cookies."""
    monkeypatch.setenv('SECRET_KEY', 'valid-production-secret-key-1234567890')
    monkeypatch.setenv('DATABASE_URL', 'postgres://user:pass@render-db-host.com/cravecart_db')

    app = create_app('production')

    # Security: Debug must be False
    assert app.config['DEBUG'] is False
    assert app.config['TESTING'] is False

    # Database: URL must be normalized to postgresql+psycopg2://
    assert app.config['SQLALCHEMY_DATABASE_URI'] == 'postgresql+psycopg2://user:pass@render-db-host.com/cravecart_db'

    # Security: Session & Remember cookies must be HTTPS-only, HttpOnly, and SameSite=Lax
    assert app.config['SESSION_COOKIE_SECURE'] is True
    assert app.config['SESSION_COOKIE_HTTPONLY'] is True
    assert app.config['SESSION_COOKIE_SAMESITE'] == 'Lax'
    assert app.config['REMEMBER_COOKIE_SECURE'] is True
    assert app.config['REMEMBER_COOKIE_HTTPONLY'] is True
    assert app.config['REMEMBER_COOKIE_SAMESITE'] == 'Lax'


def test_development_configuration(monkeypatch):
    """Verify development configuration uses SQLite, DEBUG=True, and non-HTTPS cookies."""
    monkeypatch.delenv('FLASK_ENV', raising=False)
    monkeypatch.delenv('DATABASE_URL', raising=False)

    app = create_app('development')
    assert app.config['DEBUG'] is True
    assert app.config['TESTING'] is False
    assert 'sqlite' in app.config['SQLALCHEMY_DATABASE_URI']
    assert app.config['SESSION_COOKIE_SECURE'] is False
    assert app.config['SESSION_COOKIE_HTTPONLY'] is True
    assert app.config['SESSION_COOKIE_SAMESITE'] == 'Lax'


def test_testing_configuration():
    """Verify testing configuration uses in-memory SQLite and disabled CSRF."""
    app = create_app('testing')
    assert app.config['TESTING'] is True
    assert app.config['DEBUG'] is False
    assert app.config['SQLALCHEMY_DATABASE_URI'] == 'sqlite:///:memory:'
    assert app.config['WTF_CSRF_ENABLED'] is False
