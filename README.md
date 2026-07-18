# 📋 Student Task Manager

A full-stack task management web application built for students, with authentication,
task CRUD, categories, search/filter, and a dashboard — deployed with **Docker + Nginx**.

## Tech Stack
- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF
- **Database:** SQLite
- **Frontend:** HTML5, CSS3 (custom, responsive), Vanilla JavaScript
- **Deployment:** Docker, Docker Compose, Nginx (reverse proxy)

## Features
- User registration / login / logout (hashed passwords, session-based auth, rate-limited against brute force)
- Task CRUD (create, read, update, delete)
- Task categories with color labels (server-validated hex format)
- Live search + filter tasks (keyword, category, status) via AJAX, no full page reload
- Dashboard: total / completed / pending tasks + completion rate
- Responsive UI (mobile, tablet, desktop)
- Client-side and server-side form validation (server is always authoritative)
- App-wide CSRF protection (Flask-WTF `CSRFProtect`) on every state-changing request, not just form-rendered ones

## Security notes
- Set a real, random `SECRET_KEY` via environment variable before deploying anywhere reachable by others — the app logs a warning at startup if it's still the placeholder.
- Set `SESSION_COOKIE_SECURE=true` once the app is actually served over HTTPS.
- The included rate limiter uses in-memory storage, which is fine for a single instance/demo but won't share state across multiple workers/hosts — back it with Redis for a real multi-instance deployment.

## Project Structure
```
student-task-manager/
├── backend/
│   ├── app.py               # Flask app factory
│   ├── run.py                # Entry point (used by gunicorn)
│   ├── config.py
│   ├── extensions.py         # db, login_manager
│   ├── models.py             # User, Category, Task
│   ├── forms.py              # WTForms with validators
│   ├── routes/                # Blueprints: auth, tasks, dashboard
│   ├── templates/             # Jinja2 templates
│   ├── static/css/style.css
│   ├── static/js/main.js
│   ├── instance/              # SQLite DB (created at runtime)
│   ├── requirements.txt
│   └── Dockerfile
├── nginx/
│   └── nginx.conf
├── docker-compose.yml
├── .env.example
└── .gitignore
```

## Local Development (without Docker)
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="dev-secret-key"
python run.py
# Visit http://127.0.0.1:5000
```

## Run with Docker + Nginx
```bash
# From the project root
cp .env.example .env
# edit .env and set a strong SECRET_KEY

docker compose up --build -d

# Visit http://localhost:8080
# (nginx is published as 8080:80 in docker-compose.yml — port 80 alone
# will not work unless you change that mapping)
```

Stop containers:
```bash
docker compose down
```

Rebuild after code changes:
```bash
docker compose up --build -d
```

View logs:
```bash
docker compose logs -f web
```

## Environment Variables
| Variable | Description | Default |
|---|---|---|
| SECRET_KEY | Flask session/CSRF secret | change-this-secret-key-in-production |
| DATABASE_URL | SQLAlchemy DB URI | sqlite:////app/instance/app.db |
| SESSION_COOKIE_SECURE | Only send session cookie over HTTPS | false |
| FLASK_DEBUG | Enable Werkzeug debug mode (local dev only, never in prod) | false |

## Routes Overview
| Route | Method | Description |
|---|---|---|
| /register | GET/POST | Create account |
| /login | GET/POST | Log in |
| /logout | GET | Log out |
| / | GET | Dashboard |
| /tasks | GET | List/search/filter tasks (full page) |
| /tasks/search | GET | AJAX partial used by the live filter bar |
| /tasks/new | GET/POST | Create task |
| /tasks/<id>/edit | GET/POST | Edit task |
| /tasks/<id>/delete | POST | Delete task |
| /tasks/<id>/toggle | POST | Toggle complete/pending |
| /categories | GET/POST | List/create categories |
| /categories/<id>/delete | POST | Delete category |

## License
Free to use for educational purposes.
