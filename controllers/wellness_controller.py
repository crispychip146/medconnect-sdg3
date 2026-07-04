"""Wellness activity helpers."""
from datetime import datetime, timedelta
from models.wellness import WellnessCheckin


VALID_ACTIVITIES = ["breathing", "gratitude", "grounding", "body-scan", "affirmation"]


def log_checkin(user_id, activity, duration_seconds=0, note=None):
    if activity not in VALID_ACTIVITIES:
        return None, f"Unknown activity '{activity}'."
    try:
        duration_seconds = int(duration_seconds or 0)
    except (TypeError, ValueError):
        duration_seconds = 0
    checkin = WellnessCheckin(
        user_id=user_id,
        activity=activity,
        duration_seconds=max(0, duration_seconds),
        note=note,
    )
    return checkin, None


def recent_checkins(user_id, limit=20):
    return (
        WellnessCheckin.query.filter_by(user_id=user_id)
        .order_by(WellnessCheckin.created_at.desc())
        .limit(limit)
        .all()
    )


def streak_days(user_id):
    """Count consecutive days (back from today) that the user logged at least one checkin."""
    checkins = (
        WellnessCheckin.query.filter_by(user_id=user_id)
        .order_by(WellnessCheckin.created_at.desc())
        .all()
    )
    if not checkins:
        return 0
    days = {c.created_at.date() for c in checkins}
    today = datetime.utcnow().date()
    streak = 0
    cursor = today
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak
