from datetime import datetime
from flask_login import UserMixin
from sqlalchemy.orm import validates
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

VALID_PRIORITIES = ("Low", "Medium", "High")


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    tasks = db.relationship("Task", backref="owner", lazy=True, cascade="all, delete-orphan")
    categories = db.relationship("Category", backref="owner", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    color = db.Column(db.String(20), default="#6366f1")
    # SQLite does NOT automatically index foreign key columns (unlike
    # Postgres/MySQL). Every query in routes/tasks.py filters by user_id,
    # so without an explicit index those are full table scans.
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)

    tasks = db.relationship("Task", backref="category", lazy=True)

    __table_args__ = (db.UniqueConstraint("name", "user_id", name="uq_category_user"),)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    due_date = db.Column(db.Date, nullable=True)
    priority = db.Column(db.String(10), default="Medium")  # Low, Medium, High
    is_completed = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=True, index=True)

    @validates("priority")
    def validate_priority(self, key, value):
        # Defense in depth: forms.py already restricts this via SelectField
        # choices, but that only protects the web form path. Anything that
        # creates a Task directly (scripts, future API, admin tooling) would
        # otherwise be able to store an arbitrary string here.
        if value not in VALID_PRIORITIES:
            raise ValueError(f"priority must be one of {VALID_PRIORITIES}")
        return value

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date.strftime("%Y-%m-%d") if self.due_date else None,
            "priority": self.priority,
            "is_completed": self.is_completed,
            "category": self.category.name if self.category else None,
        }
