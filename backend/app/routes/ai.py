import os
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db, limiter
from app.models.job import Job
from app.models.user import User
from app.services.ai_service import summarize_job, match_resume_to_job
from app.services.resume_parser import extract_text

ai_bp = Blueprint("ai", __name__)


@ai_bp.post("/jobs/<int:job_id>/summarize")
@jwt_required()
@limiter.limit("30 per hour")
def summarize_job_route(job_id):
    """
    Core Feature 5: AI Job Summary.
    Generates and caches (ai_summary/ai_skills/ai_rounds) on the Job row so
    repeated requests don't re-call the LLM unless force_refresh is passed.
    """
    job = Job.query.get_or_404(job_id)
    force_refresh = request.args.get("force_refresh", "false").lower() == "true"

    if job.ai_summary and not force_refresh:
        return jsonify(
            {
                "summary": job.ai_summary,
                "skills": (job.ai_skills or "").split(",") if job.ai_skills else [],
                "rounds": (job.ai_rounds or "").split(",") if job.ai_rounds else [],
                "cached": True,
            }
        )

    if not job.description:
        return jsonify({"error": "This job has no description to summarize"}), 400

    try:
        result = summarize_job(job.description)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    except Exception:
        current_app.logger.exception("AI job summary failed")
        return jsonify({"error": "AI summary generation failed. Please try again later."}), 502

    job.ai_summary = result.get("summary", "")
    job.ai_skills = ",".join(result.get("skills", []))
    job.ai_rounds = ",".join(result.get("rounds", []))
    db.session.commit()

    result["cached"] = False
    return jsonify(result)


@ai_bp.post("/resume-match/<int:job_id>")
@jwt_required()
@limiter.limit("30 per hour")
def resume_match(job_id):
    """Core Feature 6: Resume Match Score."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    job = Job.query.get_or_404(job_id)

    if not user.resume_path or not os.path.exists(user.resume_path):
        return jsonify({"error": "No resume on file. Please upload one first."}), 404

    if not job.description:
        return jsonify({"error": "This job has no description to compare against"}), 400

    try:
        resume_text = extract_text(user.resume_path)
        result = match_resume_to_job(resume_text, job.description)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    except Exception:
        current_app.logger.exception("Resume match failed")
        return jsonify({"error": "Resume matching failed. Please try again later."}), 502

    return jsonify(result)
