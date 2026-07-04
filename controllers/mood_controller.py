"""Mood tracking helper functions."""
from datetime import datetime, timedelta
from collections import OrderedDict
from models.mood import Mood


def add_mood(user_id, score, note=None):
    """Add a mood entry. Score is validated 1..10."""
    if score is None:
        return None, "Mood score is required."
    try:
        score = int(score)
    except (TypeError, ValueError):
        return None, "Mood score must be a number."
    if score < 1 or score > 10:
        return None, "Mood score must be between 1 and 10."
    mood = Mood(user_id=user_id, score=score, note=note)
    return mood, None


def recent_moods(user_id, limit=30):
    """Return the most recent moods (newest first)."""
    return (
        Mood.query.filter_by(user_id=user_id)
        .order_by(Mood.created_at.desc())
        .limit(limit)
        .all()
    )


def weekly_summary(user_id):
    """Return mood count + average score for the past 7 days."""
    cutoff = datetime.utcnow() - timedelta(days=7)
    moods = Mood.query.filter(
        Mood.user_id == user_id,
        Mood.created_at >= cutoff,
    ).all()
    if not moods:
        return {"count": 0, "average": None}
    avg = sum(m.score for m in moods) / len(moods)
    return {"count": len(moods), "average": round(avg, 2)}


def chart_series(user_id, days=14):
    """Return (labels, scores) for the last N days, oldest to newest."""
    cutoff = datetime.utcnow() - timedelta(days=days - 1)
    moods = (
        Mood.query.filter(
            Mood.user_id == user_id,
            Mood.created_at >= cutoff,
        )
        .order_by(Mood.created_at.asc())
        .all()
    )
    buckets = OrderedDict()
    today = datetime.utcnow().date()
    for i in range(days):
        d = today - timedelta(days=days - 1 - i)
        buckets[d.isoformat()] = []
    for m in moods:
        key = m.created_at.date().isoformat()
        if key in buckets:
            buckets[key].append(m.score)
    labels = list(buckets.keys())
    scores = [round(sum(v) / len(v), 1) if v else None for v in buckets.values()]
    return labels, scores
