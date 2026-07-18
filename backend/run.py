"""WSGI entry point.

- In Docker/production this module is imported by gunicorn (`run:app`) --
  the __main__ block below never executes, so it's safe.
- For plain local dev (`python run.py`), debug mode is controlled by the
  FLASK_DEBUG environment variable and defaults to OFF. It previously
  hardcoded debug=True with host=0.0.0.0, which exposes the Werkzeug
  interactive debugger (remote code execution risk) on every network
  interface -- never do that again.
"""
from app import app

if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"], host="127.0.0.1", port=5000)
