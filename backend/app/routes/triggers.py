"""
Adds two more internal-key-protected endpoints so GitHub Actions can
trigger the deadline-reminder and weekly-report jobs on a schedule,
since Render's free tier won't keep an in-process APScheduler thread
alive (the service sleeps after 15 min of no HTTP traffic).
"""
from flask import Blueprint, jsonify

from app.utils.decorators import internal_key_required

triggers_bp = Blueprint("triggers", __name__)


@triggers_bp.post("/deadline-reminders")
@internal_key_required
def trigger_deadline_reminders():
    from flask import current_app
    from app.scraper.scheduler import _run_deadline_reminders

    _run_deadline_reminders(current_app._get_current_object())
    return jsonify({"status": "deadline reminders processed"})


@triggers_bp.post("/weekly-report")
@internal_key_required
def trigger_weekly_report():
    from flask import current_app
    from app.scraper.scheduler import _run_weekly_report

    _run_weekly_report(current_app._get_current_object())
    return jsonify({"status": "weekly report processed"})
