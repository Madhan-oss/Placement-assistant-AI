from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models.application import Application, VALID_STATUSES
from app.models.job import Job

applications_bp = Blueprint("applications", __name__)


@applications_bp.get("")
@jwt_required()
def list_applications():
    user_id = get_jwt_identity()
    status = request.args.get("status")

    query = Application.query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(application_status=status)

    apps = query.order_by(Application.updated_at.desc()).all()
    return jsonify({"applications": [a.to_dict(include_job=True) for a in apps]})


@applications_bp.post("/<int:job_id>")
@jwt_required()
def upsert_application(job_id):
    """Create or update a user's application status for a given job."""
    user_id = get_jwt_identity()
    job = Job.query.get_or_404(job_id)

    data = request.get_json(silent=True) or {}
    status = data.get("application_status", "applied")
    notes = data.get("notes")

    if status not in VALID_STATUSES:
        return (
            jsonify({"error": f"Invalid status. Must be one of {', '.join(VALID_STATUSES)}"}),
            400,
        )

    application = Application.query.filter_by(user_id=user_id, job_id=job.id).first()
    if not application:
        application = Application(user_id=user_id, job_id=job.id)
        db.session.add(application)

    application.application_status = status
    if notes is not None:
        application.notes = notes
    if status != "not_applied" and not application.applied_date:
        application.applied_date = datetime.utcnow()

    db.session.commit()
    return jsonify({"application": application.to_dict(include_job=True)})


@applications_bp.delete("/<int:application_id>")
@jwt_required()
def delete_application(application_id):
    user_id = get_jwt_identity()
    application = Application.query.filter_by(id=application_id, user_id=user_id).first_or_404()
    db.session.delete(application)
    db.session.commit()
    return jsonify({"message": "Application removed"})
