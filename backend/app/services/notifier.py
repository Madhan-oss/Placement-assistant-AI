"""
Sends notifications via Telegram and Email, and records them in the
Notifications table. This module never raises on delivery failure for a
single user — it logs and continues, so one bad chat_id/email doesn't
break a batch job for everyone else.
"""
import logging
import smtplib
from email.mime.text import MIMEText
import requests
from flask import current_app

from app.extensions import db
from app.models.notification import Notification

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id: str, text: str) -> bool:
    token = current_app.config.get("TELEGRAM_BOT_TOKEN")
    if not token or not chat_id:
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        resp = requests.post(
            url, json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"}, timeout=10
        )
        resp.raise_for_status()
        return True
    except requests.RequestException:
        logger.exception("Failed to send Telegram message to chat_id=%s", chat_id)
        return False


def send_email(to_email: str, subject: str, body: str) -> bool:
    host = current_app.config.get("SMTP_HOST")
    port = current_app.config.get("SMTP_PORT")
    username = current_app.config.get("SMTP_USERNAME")
    password = current_app.config.get("SMTP_PASSWORD")
    from_email = current_app.config.get("SMTP_FROM_EMAIL") or username

    if not host or not username or not password or not to_email:
        return False

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email

    try:
        with smtplib.SMTP(host, port, timeout=10) as server:
            server.starttls()
            server.login(username, password)
            server.sendmail(from_email, [to_email], msg.as_string())
        return True
    except Exception:
        logger.exception("Failed to send email to %s", to_email)
        return False


def notify_user(user, notification_type: str, message: str, job=None, subject: str = None):
    """
    Sends a notification to a user via every channel they have configured
    (Telegram chat_id and/or email) and records a Notification row regardless
    of delivery success, so it still shows in the in-app notification center.
    """
    if user.telegram_chat_id:
        send_telegram_message(user.telegram_chat_id, message)

    if user.email:
        send_email(user.email, subject or "Placement Assistant Notification", message)

    notification = Notification(
        user_id=user.id,
        job_id=job.id if job else None,
        notification_type=notification_type,
        message=message,
    )
    db.session.add(notification)
    db.session.commit()
    return notification


def format_new_job_message(job) -> str:
    deadline_str = job.deadline.strftime("%d-%b-%Y") if job.deadline else "N/A"
    return (
        f"🆕 New Job Alert\n\n"
        f"Company: {job.company_name}\n"
        f"Role: {job.role}\n"
        f"Deadline: {deadline_str}\n"
        f"Apply: {job.apply_link or 'See portal'}"
    )


def format_deadline_reminder_message(job, days_left: int) -> str:
    if days_left <= 0:
        urgency = "Deadline Today"
    elif days_left == 1:
        urgency = "Deadline Tomorrow"
    else:
        urgency = f"Deadline in {days_left} days"
    return (
        f"⏰ {urgency}\n\n"
        f"Company: {job.company_name}\n"
        f"Role: {job.role}\n"
        f"Apply before: {job.deadline.strftime('%d-%b-%Y %I:%M %p') if job.deadline else 'N/A'}"
    )
