"""
Entrypoint for local development. In production, gunicorn imports
`app:create_app()` directly (see Dockerfile / Procfile) instead of
running this file.
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", False))
