"""Forum (peer support) helpers."""
from sqlalchemy.orm import joinedload
from models.post import Post, Comment


VALID_CATEGORIES = ["general", "anxiety", "depression", "self-care", "success-stories", "support"]


def create_post(user_id, title, body, category="general", anonymous=False):
    if not title or not body:
        return None, "Title and body are required."
    if category not in VALID_CATEGORIES:
        category = "general"
    post = Post(
        user_id=user_id,
        title=title.strip()[:200],
        body=body.strip(),
        category=category,
        anonymous=bool(anonymous),
    )
    return post, None


def list_posts(category=None, limit=50):
    q = Post.query.options(joinedload(Post.author))
    if category and category in VALID_CATEGORIES:
        q = q.filter_by(category=category)
    return q.order_by(Post.created_at.desc()).limit(limit).all()


def add_comment(user_id, post_id, body, anonymous=False):
    if not body or not body.strip():
        return None, "Comment cannot be empty."
    post = Post.query.options(joinedload(Post.author)).get(post_id)
    if not post:
        return None, "Post not found."
    comment = Comment(
        post_id=post_id,
        user_id=user_id,
        body=body.strip(),
        anonymous=bool(anonymous),
    )
    return comment, None


def get_post(post_id):
    return Post.query.options(joinedload(Post.author)).get(post_id)


def comments_for_post(post_id):
    return (
        Comment.query.options(joinedload(Comment.author))
        .filter_by(post_id=post_id)
        .order_by(Comment.created_at.asc())
        .all()
    )
