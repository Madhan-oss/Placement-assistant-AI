"""
Application factory. Keeps imports lazy/local where needed to avoid
circular imports between extensions, models, and blueprints.
"""
import logging
import os
from flask import Flask, jsonify

from app.config import get_config
from app.extensions import db, jwt, cors, limiter, scheduler


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or get_config())

    os.makedirs(app.config.get("UPLOAD_FOLDER", "/tmp/placement_resumes"), exist_ok=True)

    # ---- Extensions ----
    db.init_app(app)
    jwt.init_app(app)
    allowed_origins = [o.strip() for o in app.config["FRONTEND_URL"].split(",") if o.strip()]
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": allowed_origins}},
        supports_credentials=True,
    )
    limiter.init_app(app)

    # ---- Blueprints ----
    from app.routes.auth import auth_bp
    from app.routes.jobs import jobs_bp
    from app.routes.applications import applications_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.resume import resume_bp
    from app.routes.ai import ai_bp
    from app.routes.notifications import notifications_bp
    from app.routes.scraper_ingest import scraper_bp
    from app.routes.triggers import triggers_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(jobs_bp, url_prefix="/api/jobs")
    app.register_blueprint(applications_bp, url_prefix="/api/applications")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(resume_bp, url_prefix="/api/resume")
    app.register_blueprint(ai_bp, url_prefix="/api/ai")
    app.register_blueprint(notifications_bp, url_prefix="/api/notifications")
    app.register_blueprint(scraper_bp, url_prefix="/api/scraper")
    app.register_blueprint(triggers_bp, url_prefix="/api/triggers")

    # ---- Error handlers ----
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception("Unhandled server error")
        return jsonify({"error": "Internal server error"}), 500

    @app.errorhandler(429)
    def rate_limited(e):
        return jsonify({"error": "Rate limit exceeded, please slow down"}), 429

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    # ---- Scheduler (scraping, reminders, weekly reports) ----
    if app.config.get("SCHEDULER_ENABLED") and not scheduler.running:
        from app.scraper.scheduler import register_jobs

        register_jobs(app, scheduler)
        scheduler.start()
        app.logger.info("Background scheduler started.")

    logging.basicConfig(level=logging.INFO)

    return app
