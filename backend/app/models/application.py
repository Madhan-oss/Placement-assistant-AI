from datetime import datetime
from app.extensions import db

VALID_STATUSES = (
    "not_applied",
    "applied",
    "interview_scheduled",
    "selected",
    "rejected",
)


class Application(db.Model):
    __tablename__ = "applications"
    __table_args__ = (db.UniqueConstraint("user_id", "job_id", name="uq_user_job"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    application_status = db.Column(db.String(30), default="not_applied", index=True)
    applied_date = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self, include_job=False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "job_id": self.job_id,
            "application_status": self.application_status,
            "applied_date": self.applied_date.isoformat() if self.applied_date else None,
            "notes": self.notes,
        }
        if include_job and self.job:
            data["job"] = self.job.to_dict()
        return data
