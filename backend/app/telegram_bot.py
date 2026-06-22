"""
Standalone Telegram bot process (Additional Feature 8).

Run separately from the Flask web server, e.g.:
    python -m app.telegram_bot

It talks to the same PostgreSQL database via the Flask app context, so a
user must first link their Telegram account by sending /start, which
displays a one-time code they paste into their Profile page (the
/api/auth/me PUT endpoint sets telegram_chat_id). For simplicity here,
/start just shows the chat_id directly for the user to copy into their
profile manually.

Commands:
    /start      - show this chat's ID to link with your account
    /jobs       - list latest open jobs
    /upcoming   - jobs with deadlines in the next 7 days
    /deadlines  - alias for /upcoming
    /status     - your application status summary
"""
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from app import create_app
from app.config import get_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

flask_app = create_app()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text(
        f"👋 Welcome to Placement Assistant!\n\n"
        f"Your chat ID is: {chat_id}\n\n"
        f"Paste this into your Profile page on the web app to link notifications "
        f"to your account."
    )


async def jobs_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from app.models.job import Job

    with flask_app.app_context():
        jobs = Job.query.filter_by(status="open").order_by(Job.posted_date.desc()).limit(10).all()
        if not jobs:
            await update.message.reply_text("No open jobs right now. Check back later!")
            return

        lines = ["📋 Latest Open Jobs\n"]
        for j in jobs:
            deadline_str = j.deadline.strftime("%d-%b-%Y") if j.deadline else "N/A"
            lines.append(f"• {j.company_name} — {j.role} (deadline: {deadline_str})")
        await update.message.reply_text("\n".join(lines))


async def upcoming_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from datetime import datetime, timedelta
    from app.models.job import Job

    with flask_app.app_context():
        now = datetime.utcnow()
        jobs = (
            Job.query.filter(
                Job.deadline >= now,
                Job.deadline <= now + timedelta(days=7),
                Job.status == "open",
            )
            .order_by(Job.deadline.asc())
            .all()
        )
        if not jobs:
            await update.message.reply_text("No upcoming deadlines in the next 7 days.")
            return

        lines = ["⏰ Upcoming Deadlines\n"]
        for j in jobs:
            days_left = (j.deadline - now).days
            lines.append(f"• {j.company_name} – {days_left} day(s) left")
        await update.message.reply_text("\n".join(lines))


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from app.models.user import User
    from app.models.application import Application

    chat_id = str(update.effective_chat.id)

    with flask_app.app_context():
        user = User.query.filter_by(telegram_chat_id=chat_id).first()
        if not user:
            await update.message.reply_text(
                "I don't recognize this chat yet. Send /start and link your chat ID "
                "in your Profile page first."
            )
            return

        apps = Application.query.filter_by(user_id=user.id).all()
        if not apps:
            await update.message.reply_text("You haven't applied to any jobs yet.")
            return

        lines = [f"📌 Application Status for {user.name}\n"]
        for a in apps:
            lines.append(f"• {a.job.company_name} ({a.job.role}): {a.application_status}")
        await update.message.reply_text("\n".join(lines))


def main():
    config = get_config()
    token = config.TELEGRAM_BOT_TOKEN
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set in environment variables.")

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("jobs", jobs_command))
    application.add_handler(CommandHandler("upcoming", upcoming_command))
    application.add_handler(CommandHandler("deadlines", upcoming_command))
    application.add_handler(CommandHandler("status", status_command))

    logger.info("Telegram bot starting (long polling)...")
    application.run_polling()


if __name__ == "__main__":
    main()
