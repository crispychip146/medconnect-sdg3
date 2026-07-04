"""Resource library helpers."""
from models.wellness import Resource


VALID_CATEGORIES = ["hotline", "article", "app", "video", "guide"]


def list_resources(category=None, crisis_only=False):
    q = Resource.query
    if category and category in VALID_CATEGORIES:
        q = q.filter_by(category=category)
    if crisis_only:
        q = q.filter_by(is_crisis=True)
    return q.order_by(Resource.is_crisis.desc(), Resource.title.asc()).all()


def create_resource(title, description, url, category, audience=None, is_crisis=False):
    if not title or not description or not category:
        return None, "Title, description, and category are required."
    if category not in VALID_CATEGORIES:
        return None, f"Category must be one of: {', '.join(VALID_CATEGORIES)}."
    resource = Resource(
        title=title.strip()[:200],
        description=description.strip(),
        url=(url or "").strip() or None,
        category=category,
        audience=audience,
        is_crisis=bool(is_crisis),
    )
    return resource, None
