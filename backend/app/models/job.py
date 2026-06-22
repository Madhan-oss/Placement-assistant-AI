from datetime import datetime
from app.extensions import db


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(150), nullable=False, index=True)
    role = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    eligibility = db.Column(db.Text)
    min_cgpa = db.Column(db.Numeric(3, 2))
    eligible_departments = db.Column(db.String(255))  # comma-separated, e.g. "CSE,IT,ECE"
    eligible_years = db.Column(db.String(50))  # comma-separated, e.g. "3,4"
    deadline = db.Column(db.DateTime, index=True)
    apply_link = db.Column(db.String(500))
    posted_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(30), default="open", index=True)  # open, closed, expired
    source_job_id = db.Column(db.String(120), unique=True)  # dedupe key from Havloc

    # AI-generated fields (Core Feature 5)
    ai_summary = db.Column(db.Text)
    ai_skills = db.Column(db.Text)
    ai_rounds = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    applications = db.relationship(
        "Application", backref="job", lazy="dynamic", cascade="all, delete-orphan"
    )

    def eligible_departments_list(self):
        return [d.strip() for d in (self.eligible_departments or "").split(",") if d.strip()]

    def eligible_years_list(self):
        return [y.strip() for y in (self.eligible_years or "").split(",") if y.strip()]

    def to_dict(self, include_ai=False):
        data = {
            "id": self.id,
            "company_name": self.company_name,
            "role": self.role,
            "description": self.description,
            "eligibility": self.eligibility,
            "min_cgpa": float(self.min_cgpa) if self.min_cgpa is not None else None,
            "eligible_departments": self.eligible_departments_list(),
            "eligible_years": self.eligible_years_list(),
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "apply_link": self.apply_link,
            "posted_date": self.posted_date.isoformat() if self.posted_date else None,
            "status": self.status,
        }
        if include_ai:
            data.update(
                {
                    "ai_summary": self.ai_summary,
                    "ai_skills": self.ai_skills,
                    "ai_rounds": self.ai_rounds,
                }
            )
        return data
