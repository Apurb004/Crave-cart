import os
from flask import Flask, render_template, session
from config import config_by_name, normalize_database_url, ProductionConfig
from app.extensions import db, login_manager, csrf
from app.commands import register_commands


def create_app(config_name: str = None) -> Flask:
    """
    Application factory for CraveCart.
    Initializes extensions, registers blueprints, CLI commands, and error handlers.
    """
    app = Flask(__name__)

    # Determine configuration environment explicitly
    if config_name is None:
        flask_env = os.environ.get('FLASK_ENV')
        if flask_env:
            config_name = flask_env.strip().lower()
        else:
            # Default to development when no environment is specified
            config_name = 'development'
    else:
        config_name = str(config_name).strip().lower()

    # Fail explicitly if an unknown or invalid environment is specified
    if config_name not in config_by_name:
        valid_envs = sorted(list(set(k for k in config_by_name.keys() if k != 'default')))
        raise ValueError(
            f"Invalid configuration environment '{config_name}'. "
            f"Valid options are: {', '.join(valid_envs)}."
        )

    config_class = config_by_name[config_name]
    app.config.from_object(config_class)

    # Validate production requirements fail safely and enforce strict security
    if config_name in ('production', 'prod') or config_class == ProductionConfig:
        # 1. Require SECRET_KEY strictly from environment in production
        secret_key = os.environ.get('SECRET_KEY')
        if not secret_key or not secret_key.strip():
            raise ValueError(
                "Production configuration error: SECRET_KEY environment variable is required. "
                "Refusing to start without a secure SECRET_KEY in production."
            )
        app.config['SECRET_KEY'] = secret_key.strip()

        # 2. Require DATABASE_URL strictly from environment in production (PostgreSQL supported)
        raw_db_url = os.environ.get('DATABASE_URL')
        if not raw_db_url or not raw_db_url.strip():
            raise ValueError(
                "Production configuration error: DATABASE_URL environment variable is required. "
                "Refusing to start without a configured database connection URL in production."
            )
        db_url = normalize_database_url(raw_db_url)
        app.config['SQLALCHEMY_DATABASE_URI'] = db_url

        # 3. Explicitly enforce production security flags
        app.config['DEBUG'] = False
        app.config['TESTING'] = False
        app.config['SESSION_COOKIE_SECURE'] = True
        app.config['SESSION_COOKIE_HTTPONLY'] = True
        app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
        app.config['REMEMBER_COOKIE_SECURE'] = True
        app.config['REMEMBER_COOKIE_HTTPONLY'] = True
        app.config['REMEMBER_COOKIE_SAMESITE'] = 'Lax'

    # Initialize extensions with app context
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Register blueprints
    from app.auth import auth_bp
    from app.customer import customer_bp
    from app.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(admin_bp)

    # Register custom CLI commands
    register_commands(app)

    # Register HTTP error handlers
    register_error_handlers(app)

    # Register global context processors
    @app.context_processor
    def inject_global_data():
        cart = session.get('cart', {})
        cart_count = sum(cart.values()) if isinstance(cart, dict) else 0
        return {
            'app_name': 'CraveCart',
            'restaurant_tagline': 'Gourmet Flavors Delivered to Your Door',
            'cart_count': cart_count
        }

    return app


def register_error_handlers(app: Flask) -> None:
    """Register custom templates for standard HTTP errors."""

    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500
