"""
Application configuration loaded from environment variables.
Never hardcode secrets here — everything must come from .env / host env vars.
"""
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "postgresql://localhost/placement_assistant"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

    FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")

    # Havloc portal
    HAVLOC_USERNAME = os.environ.get("HAVLOC_USERNAME")
    HAVLOC_PASSWORD = os.environ.get("HAVLOC_PASSWORD")
    HAVLOC_LOGIN_URL = os.environ.get("HAVLOC_LOGIN_URL")
    HAVLOC_JOBS_URL = os.environ.get("HAVLOC_JOBS_URL")

    # Selenium
    CHROMEDRIVER_PATH = os.environ.get("CHROMEDRIVER_PATH") or None
    SELENIUM_HEADLESS = os.environ.get("SELENIUM_HEADLESS", "true").lower() == "true"

    # Telegram
    TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

    # Email
    SMTP_HOST = os.environ.get("SMTP_HOST")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
    SMTP_USERNAME = os.environ.get("SMTP_USERNAME")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")
    SMTP_FROM_EMAIL = os.environ.get("SMTP_FROM_EMAIL")

    # OpenAI
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    # Scheduler
    SCRAPE_INTERVAL_MINUTES = int(os.environ.get("SCRAPE_INTERVAL_MINUTES", 60))

    # Shared secret for the GitHub Actions scraper job to call /api/scraper/ingest
    INTERNAL_API_KEY = os.environ.get("INTERNAL_API_KEY")

    # Uploads
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "/tmp/placement_resumes")
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SCHEDULER_ENABLED = os.environ.get("SCHEDULER_ENABLED", "false").lower() == "true"


class ProductionConfig(BaseConfig):
    DEBUG = False
    # Defaults to FALSE: on free-tier Render, the web service sleeps after
    # 15 min idle and can't run Selenium, so scraping/reminders are handled
    # by GitHub Actions hitting /api/scraper/ingest and /api/triggers/*
    # instead of an in-process APScheduler thread. Only set this to "true"
    # if you're running on a paid always-on host with Chrome installed.
    SCHEDULER_ENABLED = os.environ.get("SCHEDULER_ENABLED", "false").lower() == "true"


class TestingConfig(BaseConfig):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "TEST_DATABASE_URL", "sqlite:///:memory:"
    )
    SCHEDULER_ENABLED = False


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config():
    env = os.environ.get("FLASK_ENV", "development")
    return config_by_name.get(env, DevelopmentConfig)
