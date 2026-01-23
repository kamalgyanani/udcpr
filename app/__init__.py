from flask import Flask
from config import Config
from app.extensions import db, login_manager

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Flask extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register Blueprints
    from app.routes.auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.main import bp as main_bp
    app.register_blueprint(main_bp)

    # Create database tables
    with app.app_context():
        from app import models # Ensure models are imported
        db.create_all()

    # CLI Commands
    import click
    @app.cli.command("seed-db")
    def seed_db():
        from app.engine.data_seeder import seed_rules
        seed_rules()
        click.echo("Database seeded successfully.")

    return app
