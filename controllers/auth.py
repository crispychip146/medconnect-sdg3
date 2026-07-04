"""Authentication helpers and decorators."""
from functools import wraps
from flask import session, redirect, url_for, flash
from models.user import User


def login_required(f):
    """Block access to a view unless a user is logged in."""
    @wraps(f)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return wrapped


def current_user():
    """Return the logged-in User object or None."""
    uid = session.get("user_id")
    if uid is None:
        return None
    return User.query.get(uid)


def register_user(username, email, password):
    """Create a new user. Returns (user, error)."""
    if not username or not email or not password:
        return None, "All fields are required."
    if len(username) < 3:
        return None, "Username must be at least 3 characters."
    if len(password) < 6:
        return None, "Password must be at least 6 characters."
    if User.query.filter_by(username=username).first():
        return None, "That username is already taken."
    if User.query.filter_by(email=email).first():
        return None, "That email is already registered."
    user = User(username=username, email=email)
    user.set_password(password)
    return user, None


def authenticate(username_or_email, password):
    """Return user if credentials match, else None."""
    user = User.query.filter(
        (User.username == username_or_email) | (User.email == username_or_email)
    ).first()
    if user and user.check_password(password):
        return user
    return None
