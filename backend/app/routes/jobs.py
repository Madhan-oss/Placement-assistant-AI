from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models.job import Job
from app.models.user import User
from app.services.eligibility import is_eligible

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.get("")
@jwt_required()
def list_jobs():
    """
    Query params:
      company, role, status, applied (true/false), eligible_only (true/false),
      search, page, per_page, sort (deadline_asc|deadline_desc|posted_desc)
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    query = Job.query

    company = request.args.get("company")
    if company:
        query = query.filter(Job.company_name.ilike(f"%{company}%"))

    role = request.args.get("role")
    if role:
        query = query.filter(Job.role.ilike(f"%{role}%"))

    status = request.args.get("status")
    if status:
        query = query.filter(Job.status == status)

    search = request.args.get("search")
    if search:
        like = f"%{search}%"
        query = query.filter(
            db.or_(Job.company_name.ilike(like), Job.role.ilike(like), Job.description.ilike(like))
        )

    sort = request.args.get("sort", "posted_desc")
    if sort == "deadline_asc":
        query = query.order_by(Job.deadline.asc())
    elif sort == "deadline_desc":
        query = query.order_by(Job.deadline.desc())
    else:
        query = query.order_by(Job.posted_date.desc())

    page = max(int(request.args.get("page", 1)), 1)
    per_page = min(max(int(request.args.get("per_page", 20)), 1), 100)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    jobs = pagination.items

    eligible_only = request.args.get("eligible_only", "false").lower() == "true"
    applied_filter = request.args.get("applied")

    results = []
    for job in jobs:
        job_dict = job.to_dict()
        elig = is_eligible(user, job) if user else {"eligible": None, "reasons": []}
        job_dict["eligibility_check"] = elig

        application = job.applications.filter_by(user_id=user_id).first()
        job_dict["application_status"] = (
            application.application_status if application else "not_applied"
        )

        if eligible_only and not elig["eligible"]:
            continue
        if applied_filter is not None:
            wants_applied = applied_filter.lower() == "true"
            is_applied = job_dict["application_status"] != "not_applied"
            if wants_applied != is_applied:
                continue

        results.append(job_dict)

    return jsonify(
        {
            "jobs": results,
            "page": page,
            "per_page": per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        }
    )


@jobs_bp.get("/<int:job_id>")
@jwt_required()
def get_job(job_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    job = Job.query.get_or_404(job_id)

    job_dict = job.to_dict(include_ai=True)
    job_dict["eligibility_check"] = is_eligible(user, job) if user else None

    application = job.applications.filter_by(user_id=user_id).first()
    job_dict["application_status"] = (
        application.application_status if application else "not_applied"
    )

    return jsonify({"job": job_dict})


@jobs_bp.get("/upcoming-deadlines")
@jwt_required()
def upcoming_deadlines():
    days = int(request.args.get("days", 7))
    now = datetime.utcnow()
    from datetime import timedelta

    cutoff = now + timedelta(days=days)
    jobs = (
        Job.query.filter(Job.deadline >= now, Job.deadline <= cutoff, Job.status == "open")
        .order_by(Job.deadline.asc())
        .all()
    )
    return jsonify({"jobs": [j.to_dict() for j in jobs]})
