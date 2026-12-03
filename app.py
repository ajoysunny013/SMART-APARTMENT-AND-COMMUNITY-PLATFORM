import os
from flask import Flask, render_template
from config import Config
from models import db
from seed import seed_database
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.resident import resident_bp
from routes.helpers import get_current_user


def create_app() -> Flask:
    """Application factory for the Smart Apartment and Community Platform."""
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(resident_bp)

    @app.context_processor
    def inject_globals():
        return {
            "current_user": get_current_user(),
            "db_engine_label": app.config.get("DB_ENGINE_LABEL", "SQLite"),
            "demo_mode": app.config.get("DEMO_MODE", True),
        }

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    with app.app_context():
        db.create_all()
        seed_database()

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)
