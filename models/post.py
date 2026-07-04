from datetime import datetime
from . import db


class Post(db.Model):
    """Forum post on the peer support board."""

    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default="general", nullable=False)
    anonymous = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    comments = db.relationship("Comment", backref="post", lazy=True, cascade="all, delete-orphan")

    @property
    def display_author(self):
        if self.anonymous:
            return "Anonymous"
        try:
            author = self.author
        except Exception:
            return "Unknown"
        return author.username if author else "Unknown"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "body": self.body,
            "category": self.category,
            "author": self.display_author,
            "anonymous": self.anonymous,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
            "comment_count": len(self.comments),
        }

    def __repr__(self):
        return f"<Post {self.title}>"


class Comment(db.Model):
    """A comment on a forum post."""

    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    anonymous = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def display_author(self):
        if self.anonymous:
            return "Anonymous"
        try:
            author = self.author
        except Exception:
            return "Unknown"
        return author.username if author else "Unknown"

    def to_dict(self):
        return {
            "id": self.id,
            "body": self.body,
            "author": self.display_author,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }

    def __repr__(self):
        return f"<Comment {self.id} on post {self.post_id}>"
