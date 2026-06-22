"""
Standalone scraper entrypoint, designed to run on GitHub Actions (or any
machine), NOT inside the hosted Flask app. It logs into Havloc, scrapes
job postings, and POSTs the results to the hosted backend's
/api/scraper/ingest endpoint — the backend then handles DB writes and
notifications.

This keeps Selenium/Chrome OFF the free-tier Render web service entirely,
which doesn't support it.

Usage:
    python -m app.scraper.run_external_scrape

Required environment variables (set as GitHub Actions secrets):
    HAVLOC_USERNAME, HAVLOC_PASSWORD, HAVLOC_LOGIN_URL, HAVLOC_JOBS_URL
    BACKEND_API_URL       e.g. https://placement-assistant-api.onrender.com/api
    INTERNAL_API_KEY      must match the value set on the Render backend
"""
import logging
import os
import sys

import requests

from app.scraper.havloc_scraper import _build_driver, login, scrape_jobs

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def main():
    havloc_username = os.environ["HAVLOC_USERNAME"]
    havloc_password = os.environ["HAVLOC_PASSWORD"]
    login_url = os.environ["HAVLOC_LOGIN_URL"]
    jobs_url = os.environ["HAVLOC_JOBS_URL"]
    backend_api_url = os.environ["BACKEND_API_URL"].rstrip("/")
    internal_key = os.environ["INTERNAL_API_KEY"]

    headers = {"X-Internal-Key": internal_key, "Content-Type": "application/json"}

    # Wake the free-tier backend up first (it may be asleep) and verify the key.
    try:
        ping = requests.get(f"{backend_api_url}/scraper/ping", headers=headers, timeout=60)
        ping.raise_for_status()
        logger.info("Backend is awake and reachable.")
    except requests.RequestException as e:
        logger.error("Could not reach backend at %s: %s", backend_api_url, e)
        sys.exit(1)

    driver = _build_driver(headless=True)
    try:
        success = login(driver, login_url, havloc_username, havloc_password)
        if not success:
            logger.error("Login failed. Aborting scrape run.")
            sys.exit(1)

        scraped_jobs = scrape_jobs(driver, jobs_url)
        if not scraped_jobs:
            logger.info("No jobs scraped this run (could be genuinely empty, or selectors need fixing).")
            return

        # Convert datetime objects to ISO strings for JSON transport;
        # the backend re-parses them with the same _parse_deadline logic.
        payload_jobs = []
        for job in scraped_jobs:
            job_copy = dict(job)
            if job_copy.get("deadline"):
                job_copy["deadline"] = job_copy["deadline"].strftime("%Y-%m-%d %H:%M")
            payload_jobs.append(job_copy)

        resp = requests.post(
            f"{backend_api_url}/scraper/ingest",
            json={"jobs": payload_jobs},
            headers=headers,
            timeout=60,
        )
        resp.raise_for_status()
        result = resp.json()
        logger.info(
            "Ingest complete: %d received, %d new, %d notifications sent.",
            result.get("received", 0),
            result.get("new_jobs", 0),
            result.get("notifications_sent", 0),
        )
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
