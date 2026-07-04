"""Application configuration.

Database selection
-------------------
By default MedConnect uses an on-disk SQLite database stored at
``instance/medconnect.db``. That file is created automatically the first
time you run ``python app.py`` — no server, no setup.

If you want to point at a different database (Postgres, MySQL, etc.)
without changing any code, set the ``DATABASE_URL`` environment variable
to a SQLAlchemy URL, e.g.:

    export DATABASE_URL="postgresql://user:pass@localhost/medconnect"
    python app.py

When ``DATABASE_URL`` is not set, MedConnect falls back to SQLite.
"""

import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "medconnect-dev-secret-key-change-in-production"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or (
        "sqlite:///" + os.path.join(basedir, "instance", "medconnect.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False