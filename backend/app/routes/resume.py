import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models.user import User
from app.services.resume_parser import extract_text, UnsupportedFileTypeError

resume_bp = Blueprint("resume", __name__)

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


@resume_bp.post("/upload")
@jwt_required()
def upload_resume():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if "resume" not in request.files:
        return jsonify({"error": "No file part named 'resume' in the request"}), 400

    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Only .pdf and .docx files are supported"}), 400

    filename = f"{user_id}_{uuid.uuid4().hex}{ext}"
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, secure_filename(filename))
    file.save(file_path)

    try:
        extract_text(file_path)  # validate it's parseable before saving the reference
    except UnsupportedFileTypeError as e:
        os.remove(file_path)
        return jsonify({"error": str(e)}), 400
    except Exception:
        os.remove(file_path)
        current_app.logger.exception("Failed to parse uploaded resume")
        return jsonify({"error": "Could not read this file. Is it a valid PDF/DOCX?"}), 400

    # Remove old resume file if present
    if user.resume_path and os.path.exists(user.resume_path):
        try:
            os.remove(user.resume_path)
        except OSError:
            pass

    user.resume_path = file_path
    db.session.commit()

    return jsonify({"message": "Resume uploaded successfully", "resume_path": file_path})


@resume_bp.get("/text")
@jwt_required()
def get_resume_text():
    """Returns extracted plain text of the current user's stored resume."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user.resume_path or not os.path.exists(user.resume_path):
        return jsonify({"error": "No resume on file. Please upload one first."}), 404

    text = extract_text(user.resume_path)
    return jsonify({"text": text})
