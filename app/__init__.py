import os
from datetime import datetime, timezone
from flask import Flask, render_template
from dotenv import load_dotenv

from app.extensions import db, migrate, login_manager, csrf

# Load environment variables
load_dotenv()

def create_app(config_class=None):
    app = Flask(__name__)
    
    # Configure the application
    if config_class is None:
        app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')
        app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///app.db')
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    else:
        app.config.update(config_class)
        
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    
    # Configure Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Lütfen giriş yapın.'
    login_manager.login_message_category = 'warning'
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return db.session.get(User, int(user_id))
        
    # Register Custom Error Handlers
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
        
    # Register Blueprints
    from app.auth import auth_bp
    from app.main import main_bp
    from app.inventory import inventory_bp
    from app.requests import requests_bp
    from app.admin import admin_bp
    from app.api import api_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(requests_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)
    
    # Register CLI commands
    from app.cli import register_commands
    register_commands(app)
    
    # Add context processor to make utility info available in all templates
    @app.context_processor
    def utility_processor():
        return dict(
            now=lambda: datetime.now(timezone.utc)
        )
        
    return app
