from datetime import datetime
from app.extensions import db


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id", ondelete="CASCADE"))
    notification_type = db.Column(db.String(40), nullable=False)
    # new_job, deadline_reminder, weekly_report, status_update
    message = db.Column(db.Text)
    is_read = db.Column(db.Boolean, default=False)
    sent_time = db.Column(db.DateTime, default=datetime.utcnow)

    job = db.relationship("Job")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "job_id": self.job_id,
            "notification_type": self.notification_type,
            "message": self.message,
            "is_read": self.is_read,
            "sent_time": self.sent_time.isoformat() if self.sent_time else None,
            "job": self.job.to_dict() if self.job else None,
        }
