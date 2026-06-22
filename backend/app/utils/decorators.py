"""
Decorator for endpoints that should only be callable by trusted automation
(e.g. the GitHub Actions scraper job), not by regular logged-in users.
Checks a shared secret in the X-Internal-Key header against
INTERNAL_API_KEY in the environment.
"""
from functools import wraps
from flask import request, jsonify, current_app


def internal_key_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        expected = current_app.config.get("INTERNAL_API_KEY")
        provided = request.headers.get("X-Internal-Key")

        if not expected:
            return jsonify({"error": "INTERNAL_API_KEY is not configured on the server"}), 503
        if not provided or provided != expected:
            return jsonify({"error": "Invalid or missing internal API key"}), 401

        return f(*args, **kwargs)

    return decorated
