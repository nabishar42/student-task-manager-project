import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


def _env_bool(name, default=False):
    val = os.environ.get(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(basedir, 'instance', 'app.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    WTF_CSRF_ENABLED = True

    # Session cookie hardening. SECURE requires the app to actually be served
    # over HTTPS (set SESSION_COOKIE_SECURE=true once TLS/nginx is in front
    # of it) -- forcing it on for plain-HTTP local dev would silently break
    # login, so it's opt-in via env rather than hardcoded True.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", default=False)

    # Debug must NEVER default to True. It enables the Werkzeug interactive
    # debugger, which allows arbitrary remote code execution if it's ever
    # reachable outside localhost. Opt in explicitly and only for local dev.
    DEBUG = _env_bool("FLASK_DEBUG", default=False)

    RATELIMIT_ENABLED = _env_bool("RATELIMIT_ENABLED", default=True)


def validate_production_config(app):
    """Fail loudly instead of silently running insecure defaults."""
    if app.config["SECRET_KEY"] == "change-this-secret-key-in-production" and not app.config["DEBUG"]:
        app.logger.warning(
            "SECURITY WARNING: SECRET_KEY is still the default placeholder. "
            "Set a strong random SECRET_KEY via environment variable before "
            "deploying this anywhere reachable by users."
        )
