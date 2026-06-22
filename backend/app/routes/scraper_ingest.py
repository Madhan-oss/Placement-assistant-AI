"""
Ingest endpoint for the externally-run scraper (GitHub Actions cron job).

The hosted backend (Render free tier) cannot run Selenium/Chrome, so the
actual scraping happens elsewhere — on GitHub Actions' runners, or your
own machine — and the result is POSTed here. This endpoint does the same
job as `scraper/havloc_scraper.py`'s save_jobs() + send_notifications(),
just triggered over HTTP instead of an in-process scheduler.
"""
from flask import Blueprint, request, jsonify, current_app

from app.utils.decorators import internal_key_required
from app.scraper.havloc_scraper import save_jobs, _parse_deadline
from app.services.notifier import notify_user, format_new_job_message
from app.services.eligibility import is_eligible
from app.models.user import User

scraper_bp = Blueprint("scraper", __name__)


@scraper_bp.post("/ingest")
@internal_key_required
def ingest_jobs():
    """
    Body: { "jobs": [ { company_name, role, description, eligibility,
                         deadline (string), apply_link, source_job_id }, ... ] }

    deadline strings are parsed with the same _parse_deadline() logic used
    by the in-process scraper, so formats stay consistent in one place.
    """
    data = request.get_json(silent=True) or {}
    raw_jobs = data.get("jobs", [])

    if not isinstance(raw_jobs, list):
        return jsonify({"error": "'jobs' must be a list"}), 400

    parsed_jobs = []
    for job in raw_jobs:
        if not job.get("company_name") or not job.get("role"):
            continue
        parsed_jobs.append(
            {
                "company_name": job["company_name"],
                "role": job["role"],
                "description": job.get("description"),
                "eligibility": job.get("eligibility"),
                "deadline": _parse_deadline(job.get("deadline")) if job.get("deadline") else None,
                "apply_link": job.get("apply_link"),
                "source_job_id": job.get("source_job_id")
                or f"{job['company_name']}|{job['role']}|{job.get('deadline')}",
            }
        )

    new_jobs = save_jobs(parsed_jobs)

    notified = 0
    if new_jobs:
        users = User.query.all()
        for job in new_jobs:
            message = format_new_job_message(job)
            for user in users:
                if is_eligible(user, job)["eligible"]:
                    notify_user(
                        user,
                        notification_type="new_job",
                        message=message,
                        job=job,
                        subject=f"New Job Alert: {job.company_name}",
                    )
                    notified += 1

    current_app.logger.info(
        "Ingest: received %d jobs, %d new, %d notifications sent.",
        len(raw_jobs),
        len(new_jobs),
        notified,
    )

    return jsonify(
        {
            "received": len(raw_jobs),
            "new_jobs": len(new_jobs),
            "notifications_sent": notified,
        }
    )


@scraper_bp.get("/ping")
@internal_key_required
def ping():
    """Lets the GitHub Actions job verify the backend is awake/reachable
    and the key is valid, before it spends time scraping."""
    return jsonify({"status": "ok"})
