"""All HTTP routes for MedConnect."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, abort

from models import db
from controllers.auth import (
    login_required, current_user, register_user, authenticate
)
from controllers import (
    mood_controller, forum_controller,
    resources_controller, wellness_controller
)


main_bp = Blueprint("main", __name__)
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
mood_bp = Blueprint("mood", __name__, url_prefix="/mood")
forum_bp = Blueprint("forum", __name__, url_prefix="/forum")
resources_bp = Blueprint("resources", __name__, url_prefix="/resources")
wellness_bp = Blueprint("wellness", __name__, url_prefix="/wellness")


# ---------- Public pages ----------

@main_bp.route("/")
def index():
    user = current_user()
    stats = {}
    if user:
        stats["mood_summary"] = mood_controller.weekly_summary(user.id)
        stats["streak"] = wellness_controller.streak_days(user.id)
    return render_template("index.html", user=user, stats=stats)


@main_bp.route("/about")
def about():
    return render_template("about.html", user=current_user())


@main_bp.route("/crisis")
def crisis():
    crisis_resources = resources_controller.list_resources(crisis_only=True)
    return render_template("crisis.html", user=current_user(), resources=crisis_resources)


# ---------- Auth ----------

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user, err = register_user(
            request.form.get("username", "").strip(),
            request.form.get("email", "").strip().lower(),
            request.form.get("password", ""),
        )
        if err:
            flash(err, "error")
            return render_template("auth/register.html", user=current_user())
        db.session.add(user)
        db.session.commit()
        session["user_id"] = user.id
        flash("Welcome to MedConnect!", "success")
        return redirect(url_for("main.index"))
    return render_template("auth/register.html", user=current_user())


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = authenticate(
            request.form.get("identifier", "").strip(),
            request.form.get("password", ""),
        )
        if not user:
            flash("Invalid credentials.", "error")
            return render_template("auth/login.html", user=current_user())
        session["user_id"] = user.id
        flash(f"Welcome back, {user.username}.", "success")
        return redirect(url_for("main.index"))
    return render_template("auth/login.html", user=current_user())


@auth_bp.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))


# ---------- Mood ----------

@mood_bp.route("/")
@login_required
def mood_home():
    user = current_user()
    moods = mood_controller.recent_moods(user.id, limit=14)
    summary = mood_controller.weekly_summary(user.id)
    labels, scores = mood_controller.chart_series(user.id, days=14)
    has_chart_data = any(s is not None for s in scores)
    return render_template(
        "mood/index.html",
        user=user,
        moods=moods,
        summary=summary,
        chart_labels=labels,
        chart_scores=scores,
        has_chart_data=has_chart_data,
    )


@mood_bp.route("/log", methods=["POST"])
@login_required
def mood_log():
    user = current_user()
    mood, err = mood_controller.add_mood(
        user.id,
        request.form.get("score"),
        request.form.get("note"),
    )
    if err:
        flash(err, "error")
        return redirect(url_for("mood.mood_home"))
    db.session.add(mood)
    db.session.commit()
    flash("Mood logged. Thank you for checking in with yourself.", "success")
    return redirect(url_for("mood.mood_home"))


# ---------- Forum ----------

@forum_bp.route("/")
def forum_index():
    category = request.args.get("category")
    posts = forum_controller.list_posts(category=category)
    return render_template(
        "forum/index.html",
        user=current_user(),
        posts=posts,
        categories=forum_controller.VALID_CATEGORIES,
        current_category=category,
    )


@forum_bp.route("/new", methods=["GET", "POST"])
@login_required
def forum_new():
    if request.method == "POST":
        post, err = forum_controller.create_post(
            current_user().id,
            request.form.get("title", ""),
            request.form.get("body", ""),
            request.form.get("category", "general"),
            anonymous=request.form.get("anonymous") == "on",
        )
        if err:
            flash(err, "error")
            return render_template(
                "forum/new.html",
                user=current_user(),
                categories=forum_controller.VALID_CATEGORIES,
            )
        db.session.add(post)
        db.session.commit()
        flash("Your post is live. Thank you for sharing.", "success")
        return redirect(url_for("forum.forum_view", post_id=post.id))
    return render_template(
        "forum/new.html",
        user=current_user(),
        categories=forum_controller.VALID_CATEGORIES,
    )


@forum_bp.route("/<int:post_id>", methods=["GET", "POST"])
def forum_view(post_id):
    post = forum_controller.get_post(post_id)
    if not post:
        abort(404)
    if request.method == "POST":
        if "user_id" not in session:
            flash("Please log in to comment.", "warning")
            return redirect(url_for("auth.login"))
        comment, err = forum_controller.add_comment(
            current_user().id,
            post_id,
            request.form.get("body", ""),
            anonymous=request.form.get("anonymous") == "on",
        )
        if err:
            flash(err, "error")
        else:
            db.session.add(comment)
            db.session.commit()
            flash("Comment posted.", "success")
        return redirect(url_for("forum.forum_view", post_id=post_id))
    comments = forum_controller.comments_for_post(post_id)
    return render_template(
        "forum/view.html",
        user=current_user(),
        post=post,
        comments=comments,
    )


# ---------- Resources ----------

@resources_bp.route("/")
def resources_index():
    category = request.args.get("category")
    resources = resources_controller.list_resources(category=category)
    return render_template(
        "resources/index.html",
        user=current_user(),
        resources=resources,
        categories=resources_controller.VALID_CATEGORIES,
        current_category=category,
    )


@resources_bp.route("/api")
def resources_api():
    category = request.args.get("category")
    items = resources_controller.list_resources(category=category)
    return jsonify([r.to_dict() for r in items])


# ---------- Wellness ----------

@wellness_bp.route("/")
@login_required
def wellness_home():
    user = current_user()
    checkins = wellness_controller.recent_checkins(user.id)
    streak = wellness_controller.streak_days(user.id)
    return render_template(
        "wellness/index.html",
        user=user,
        checkins=checkins,
        streak=streak,
        activities=wellness_controller.VALID_ACTIVITIES,
    )


@wellness_bp.route("/log", methods=["POST"])
@login_required
def wellness_log():
    user = current_user()
    checkin, err = wellness_controller.log_checkin(
        user.id,
        request.form.get("activity", ""),
        duration_seconds=request.form.get("duration_seconds", 0),
        note=request.form.get("note"),
    )
    if err:
        flash(err, "error")
    else:
        db.session.add(checkin)
        db.session.commit()
        flash("Wellness check-in saved. Be proud of the small steps.", "success")
    return redirect(url_for("wellness.wellness_home"))


def register_blueprints(app):
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(mood_bp)
    app.register_blueprint(forum_bp)
    app.register_blueprint(resources_bp)
    app.register_blueprint(wellness_bp)
