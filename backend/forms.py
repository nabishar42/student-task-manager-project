from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, DateField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional, Regexp


class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=30)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, message="Password must be at least 6 characters.")])
    confirm_password = PasswordField(
        "Confirm Password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )
    submit = SubmitField("Register")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember Me")
    submit = SubmitField("Login")


class TaskForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=1000)])
    due_date = DateField("Due Date", validators=[Optional()], format="%Y-%m-%d")
    priority = SelectField("Priority", choices=[("Low", "Low"), ("Medium", "Medium"), ("High", "High")])
    category = SelectField("Category", coerce=int, validators=[Optional()])
    submit = SubmitField("Save Task")


class CategoryForm(FlaskForm):
    name = StringField("Category Name", validators=[DataRequired(), Length(max=50)])
    # The <input type="color"> widget always sends a well-formed #rrggbb
    # value, but that's only a client-side convention -- a raw POST request
    # (curl, a bot, a modified request) can put anything here. Enforce the
    # format server-side too rather than trusting the input type.
    color = StringField(
        "Color",
        validators=[
            Optional(),
            Regexp(r"^#[0-9A-Fa-f]{6}$", message="Color must be a valid hex code, e.g. #6366f1."),
        ],
    )
    submit = SubmitField("Add Category")
