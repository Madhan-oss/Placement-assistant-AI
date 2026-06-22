from datetime import datetime, timedelta
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from app.extensions import db
from app.models.job import Job
from app.models.application import Application
from app.models.user import User
from app.services.eligibility import is_eligible

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/stats")
@jwt_required()
def stats():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    total_jobs = Job.query.count()

    all_open_jobs = Job.query.filter_by(status="open").all()
    eligible_count = sum(1 for j in all_open_jobs if is_eligible(user, j)["eligible"]) if user else 0

    applied_count = Application.query.filter(
        Application.user_id == user_id, Application.application_status != "not_applied"
    ).count()

    now = datetime.utcnow()
    upcoming_count = Job.query.filter(
        Job.deadline >= now, Job.deadline <= now + timedelta(days=7), Job.status == "open"
    ).count()

    return jsonify(
        {
            "total_jobs": total_jobs,
            "eligible_jobs": eligible_count,
            "applied_jobs": applied_count,
            "upcoming_deadlines": upcoming_count,
        }
    )


@dashboard_bp.get("/charts/applications-per-month")
@jwt_required()
def applications_per_month():
    user_id = get_jwt_identity()
    rows = (
        db.session.query(
            func.to_char(Application.applied_date, "YYYY-MM").label("month"),
            func.count(Application.id),
        )
        .filter(Application.user_id == user_id, Application.applied_date.isnot(None))
        .group_by("month")
        .order_by("month")
        .all()
    )
    return jsonify({"data": [{"month": m, "count": c} for m, c in rows]})


@dashboard_bp.get("/charts/jobs-by-company")
@jwt_required()
def jobs_by_company():
    rows = (
        db.session.query(Job.company_name, func.count(Job.id))
        .group_by(Job.company_name)
        .order_by(func.count(Job.id).desc())
        .limit(10)
        .all()
    )
    return jsonify({"data": [{"company": c, "count": n} for c, n in rows]})


@dashboard_bp.get("/charts/jobs-by-status")
@jwt_required()
def jobs_by_status():
    rows = db.session.query(Job.status, func.count(Job.id)).group_by(Job.status).all()
    return jsonify({"data": [{"status": s, "count": n} for s, n in rows]})


@dashboard_bp.get("/recent-jobs")
@jwt_required()
def recent_jobs():
    jobs = Job.query.order_by(Job.posted_date.desc()).limit(10).all()
    return jsonify({"jobs": [j.to_dict() for j in jobs]})
