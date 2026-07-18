import os
from flask import Flask, render_template
from sqlalchemy import event
from sqlalchemy.engine import Engine
from config import Config, validate_production_config
from extensions import db, login_manager, csrf, limiter


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    validate_production_config(app)

    # Ensure instance folder exists (for SQLite file)
    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # SQLite doesn't enforce foreign keys or use WAL journaling by default.
    # WAL lets readers and writers coexist far more gracefully under the
    # multi-worker gunicorn setup used in Docker, and FK enforcement catches
    # bugs (e.g. orphaned rows) that would otherwise fail silently.
    if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite"):
        @event.listens_for(Engine, "connect")
        def _set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.close()

    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from routes.auth import auth_bp
    from routes.tasks import tasks_bp
    from routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(dashboard_bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(429)
    def rate_limited(e):
        return render_template("429.html"), 429

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    # Local-only convenience runner. Debug is controlled by FLASK_DEBUG env
    # var (defaults False) -- see config.py. Production uses gunicorn via
    # run.py / Dockerfile, which never hits this block.
    app.run(debug=app.config["DEBUG"], host="127.0.0.1", port=5000)
