import os
import sys

from dotenv import load_dotenv
from flask import Flask

from app.extensions import csrf, db, login_manager, migrate


load_dotenv()


def create_app(config_object=None):
    app = Flask(__name__)

    if config_object:
        app.config.from_object(config_object)
    else:
        config_name = os.getenv("APP_ENV", "development")
        if config_name == "testing":
            app.config.from_object("config.TestingConfig")
        elif config_name == "production":
            app.config.from_object("config.ProductionConfig")
        else:
            app.config.from_object("config.DevelopmentConfig")

    if os.getenv("APP_ENV") == "production" and app.config["SECRET_KEY"] == "dev-only-change-me":
        raise RuntimeError("SECRET_KEY must be configured in production.")

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    from app.services.telemetry import configure_telemetry
    configure_telemetry(app)

    from app.services.storage_service import signed_image_url
    app.jinja_env.filters["blob_src"] = signed_image_url

    from app.models import Booking, Resource, User

    @login_manager.user_loader
    def load_user(user_id):
        user = db.session.get(User, int(user_id))
        return user if user and user.is_active else None

    from app.routes.main import main_bp

    app.register_blueprint(main_bp)

    @app.errorhandler(403)
    def forbidden(error):
        from flask import render_template
        return render_template("error.html", code=403, title="Forbidden", message="You do not have permission to access this page."), 403

    @app.errorhandler(404)
    def not_found(error):
        from flask import render_template
        return render_template("error.html", code=404, title="Not found", message="The page or resource could not be found."), 404

    @app.errorhandler(500)
    def server_error(error):
        from flask import render_template
        db.session.rollback()
        return render_template("error.html", code=500, title="Server error", message="An unexpected error occurred. Please try again."), 500

    with app.app_context():
        database_url = app.config["SQLALCHEMY_DATABASE_URI"]
        is_migration_command = "db" in sys.argv
        if app.config["TESTING"] or (database_url.startswith("sqlite") and not is_migration_command):
            db.create_all()

    @app.cli.command("seed-resources")
    def seed_resources():
        """Create sample resources for local development."""
        import click
        samples = [
            ("Computer Lab A", "Laboratory", "High-performance computing laboratory.", "Engineering Wing", 24),
            ("Meeting Room 204", "Meeting Room", "Conference room with presentation equipment.", "Library Building", 8),
            ("Lecture Hall 5", "Classroom", "Large lecture hall for classes and events.", "Main Campus", 120),
        ]
        created = 0
        for name, category, description, location, capacity in samples:
            existing = db.session.execute(db.select(Resource).where(Resource.name == name)).scalar_one_or_none()
            if existing is None:
                db.session.add(Resource(
                    name=name,
                    category=category,
                    description=description,
                    location=location,
                    capacity=capacity,
                ))
                created += 1
        db.session.commit()
        click.echo(f"Created {created} resources.")

    @app.cli.command("init-admin")
    def init_admin():
        """Create the first administrator account."""
        import click

        full_name = click.prompt("Full name")
        email = click.prompt("Email").strip().lower()
        password = click.prompt("Password", hide_input=True, confirmation_prompt=True)

        existing = db.session.execute(db.select(User).where(User.email == email)).scalar_one_or_none()
        if existing:
            click.echo("An account with that email already exists.")
            return

        admin = User(full_name=full_name, email=email, role="admin")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        click.echo("Administrator account created.")

    return app
