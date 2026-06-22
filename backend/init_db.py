"""
Initializes database tables using SQLAlchemy metadata (alternative to
running migrations/schema.sql directly with psql). Safe to re-run —
create_all() only creates tables that don't already exist.

Usage:
    python init_db.py
"""
from app import create_app
from app.extensions import db
from app.models import User, Job, Application, Notification  # noqa: F401 (ensures models are registered)

app = create_app()

with app.app_context():
    db.create_all()
    print("Database tables created (or already existed).")
