from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"

# App-wide CSRF protection. Having WTF_CSRF_ENABLED=True in config only
# protects individual FlaskForm submissions (validate_on_submit()) -- it does
# NOT protect plain <form> POSTs like task delete/toggle/category delete.
# Registering CSRFProtect(app) enforces a valid token on every state-changing
# request (POST/PUT/PATCH/DELETE) app-wide, closing that gap.
csrf = CSRFProtect()

# Basic brute-force / abuse protection on auth endpoints.
# Uses in-memory storage by default, which is fine for a single-process
# deployment/demo but resets on restart and won't share state across
# multiple gunicorn workers or hosts. For a real multi-instance production
# deployment, back this with Redis (storage_uri="redis://...").
limiter = Limiter(key_func=get_remote_address, default_limits=[])
