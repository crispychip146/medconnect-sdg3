"""MedConnect application entry point."""
import os

from flask import Flask

from config import Config
from models import db
from models.user import User
from models.mood import Mood
from models.post import Post, Comment
from models.wellness import Resource, WellnessCheckin

from routes.routes import register_blueprints
from utils.seed_data import run_all


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(os.path.join(os.path.dirname(__file__), "instance"), exist_ok=True)
    db.init_app(app)

    with app.app_context():
        db.create_all()
        run_all()

    register_blueprints(app)

    @app.context_processor
    def inject_user():
        from controllers.auth import current_user
        return {"user": current_user()}

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
