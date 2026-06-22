"""
Registers all background jobs:
  - Hourly: check_new_jobs + send_notifications (Core Feature 1)
  - Daily: deadline reminders at 3 days / 1 day / day-of (Core Feature 2)
  - Weekly (Sunday): placement report (Additional Feature 10)

All jobs run inside an explicit Flask app context since APScheduler runs
them on background threads outside the normal request lifecycle.
"""
import logging
from datetime import datetime, timedelta

from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)


def register_jobs(app, scheduler):
    interval_minutes = app.config.get("SCRAPE_INTERVAL_MINUTES", 60)

    scheduler.add_job(
        func=lambda: _run_scrape_cycle(app),
        trigger="interval",
        minutes=interval_minutes,
        id="scrape_jobs_cycle",
        replace_existing=True,
        max_instances=1,
    )

    scheduler.add_job(
        func=lambda: _run_deadline_reminders(app),
        trigger=CronTrigger(hour=8, minute=0),  # once daily at 08:00 server time
        id="deadline_reminders",
        replace_existing=True,
        max_instances=1,
    )

    scheduler.add_job(
        func=lambda: _run_weekly_report(app),
        trigger=CronTrigger(day_of_week="sun", hour=18, minute=0),
        id="weekly_report",
        replace_existing=True,
        max_instances=1,
    )

    logger.info(
        "Registered scheduled jobs: scrape every %d min, daily reminders at 08:00, "
        "weekly report Sundays at 18:00.",
        interval_minutes,
    )


def _run_scrape_cycle(app):
    from app.scraper.havloc_scraper import check_new_jobs, send_notifications

    with app.app_context():
        try:
            new_jobs = check_new_jobs(app)
            if new_jobs:
                send_notifications(app, new_jobs)
        except Exception:
            logger.exception("Scheduled scrape cycle failed.")


def _run_deadline_reminders(app):
    from app.extensions import db
    from app.models.job import Job
    from app.models.user import User
    from app.models.application import Application
    from app.services.eligibility import is_eligible
    from app.services.notifier import notify_user, format_deadline_reminder_message

    with app.app_context():
        try:
            now = datetime.utcnow()
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

            targets = {
                3: (today_start + timedelta(days=3), today_start + timedelta(days=4)),
                1: (today_start + timedelta(days=1), today_start + timedelta(days=2)),
                0: (today_start, today_start + timedelta(days=1)),
            }

            users = User.query.all()

            for days_left, (start, end) in targets.items():
                jobs = Job.query.filter(
                    Job.deadline >= start, Job.deadline < end, Job.status == "open"
                ).all()

                for job in jobs:
                    message = format_deadline_reminder_message(job, days_left)
                    for user in users:
                        # Only remind users who are eligible AND haven't already applied.
                        if not is_eligible(user, job)["eligible"]:
                            continue
                        application = Application.query.filter_by(
                            user_id=user.id, job_id=job.id
                        ).first()
                        if application and application.application_status not in (
                            "not_applied",
                        ):
                            continue
                        notify_user(
                            user,
                            notification_type="deadline_reminder",
                            message=message,
                            job=job,
                            subject=f"Deadline Reminder: {job.company_name}",
                        )
        except Exception:
            logger.exception("Deadline reminder job failed.")


def _run_weekly_report(app):
    from app.models.job import Job
    from app.models.user import User
    from app.models.application import Application
    from app.services.eligibility import is_eligible
    from app.services.notifier import notify_user

    with app.app_context():
        try:
            now = datetime.utcnow()
            week_ago = now - timedelta(days=7)

            new_jobs_this_week = Job.query.filter(Job.posted_date >= week_ago).all()
            users = User.query.all()

            for user in users:
                eligible_jobs = [j for j in new_jobs_this_week if is_eligible(user, j)["eligible"]]
                applied_count = Application.query.filter(
                    Application.user_id == user.id,
                    Application.applied_date >= week_ago,
                ).count()
                selected_count = Application.query.filter(
                    Application.user_id == user.id,
                    Application.application_status == "selected",
                ).count()

                message = (
                    f"📊 Weekly Placement Report\n\n"
                    f"New Jobs This Week: {len(new_jobs_this_week)}\n"
                    f"Eligible For You: {len(eligible_jobs)}\n"
                    f"You Applied To: {applied_count}\n"
                    f"Total Selections So Far: {selected_count}"
                )
                notify_user(
                    user,
                    notification_type="weekly_report",
                    message=message,
                    subject="Your Weekly Placement Report",
                )
        except Exception:
            logger.exception("Weekly report job failed.")
