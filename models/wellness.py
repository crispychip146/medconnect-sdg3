from datetime import datetime
from . import db


class Resource(db.Model):
    """Curated mental health resource."""

    __tablename__ = "resources"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    url = db.Column(db.String(500), nullable=True)
    category = db.Column(db.String(80), nullable=False)  # hotline, article, app, video, guide
    audience = db.Column(db.String(120), nullable=True)
    is_crisis = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "url": self.url,
            "category": self.category,
            "audience": self.audience,
            "is_crisis": self.is_crisis,
        }

    def __repr__(self):
        return f"<Resource {self.title}>"


class WellnessCheckin(db.Model):
    """Record of completed wellness activity."""

    __tablename__ = "wellness_checkins"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    activity = db.Column(db.String(80), nullable=False)  # breathing, gratitude, grounding
    duration_seconds = db.Column(db.Integer, default=0)
    note = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "activity": self.activity,
            "duration_seconds": self.duration_seconds,
            "note": self.note,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }

    def __repr__(self):
        return f"<WellnessCheckin {self.activity} by user {self.user_id}>"
