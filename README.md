# 📋 Student Task Manager

A full-stack task management web application built for students, with authentication,
task CRUD, categories, search/filter, and a dashboard — deployed with **Docker + Nginx**.

## Tech Stack
- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF
- **Database:** SQLite
- **Frontend:** HTML5, CSS3 (custom, responsive), Vanilla JavaScript
- **Deployment:** Docker, Docker Compose, Nginx (reverse proxy)

## Features
- User registration / login / logout (hashed passwords, session-based auth)
- Task CRUD (create, read, update, delete)
- Task categories with color labels
- Search + filter tasks (by keyword, category, status)
- Dashboard: total / completed / pending tasks + completion rate
- Fully responsive UI (mobile, tablet, desktop)
- Client-side and server-side form validation
- CSRF protection on all forms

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

# Visit http://localhost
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

## Routes Overview
| Route | Method | Description |
|---|---|---|
| /register | GET/POST | Create account |
| /login | GET/POST | Log in |
| /logout | GET | Log out |
| / | GET | Dashboard |
| /tasks | GET | List/search/filter tasks |
| /tasks/new | GET/POST | Create task |
| /tasks/<id>/edit | GET/POST | Edit task |
| /tasks/<id>/delete | POST | Delete task |
| /tasks/<id>/toggle | POST | Toggle complete/pending |
| /categories | GET/POST | List/create categories |
| /categories/<id>/delete | POST | Delete category |

## License
Free to use for educational purposes.
