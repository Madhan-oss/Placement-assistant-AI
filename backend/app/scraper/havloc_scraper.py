"""
Selenium-based scraper for the Havloc placement portal.

IMPORTANT: The CSS selectors / XPath expressions below are PLACEHOLDERS.
They are written generically based on common placement-portal layouts, but
they will almost certainly need to be adjusted to match the real Havloc
DOM. Inspect the live page (right-click → Inspect) and update the
SELECTORS dict below accordingly. Every place you need to check is marked
with `# TODO: VERIFY SELECTOR`.

Functions (as required by the spec):
    login()
    scrape_jobs()
    save_jobs()
    check_new_jobs()
    send_notifications()

Session persistence: cookies are pickled to disk so repeated scheduler runs
don't have to log in every single time. If the saved session is invalid,
the scraper automatically falls back to a fresh login.
"""
import logging
import os
import pickle
import time
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

COOKIE_PATH = "/tmp/havloc_session.pkl"

# ---------------------------------------------------------------------------
# SELECTORS — adjust these to match the real Havloc DOM.
# ---------------------------------------------------------------------------
SELECTORS = {
    "login": {
        "username_field": "input#username",      # TODO: VERIFY SELECTOR
        "password_field": "input#password",       # TODO: VERIFY SELECTOR
        "submit_button": "button[type='submit']",  # TODO: VERIFY SELECTOR
        "success_indicator": ".dashboard, #dashboard",  # element only present once logged in
    },
    "jobs_list": {
        "job_card": ".job-card, .job-listing-item",   # TODO: VERIFY SELECTOR
        "company_name": ".company-name",                # TODO: VERIFY SELECTOR
        "role": ".job-role, .job-title",                # TODO: VERIFY SELECTOR
        "description": ".job-description",              # TODO: VERIFY SELECTOR
        "eligibility": ".eligibility-criteria",          # TODO: VERIFY SELECTOR
        "deadline": ".deadline, .last-date",             # TODO: VERIFY SELECTOR
        "apply_link": "a.apply-link",                    # TODO: VERIFY SELECTOR
        "job_id_attr": "data-job-id",                    # attribute on job_card holding a unique id
    },
}


def _build_driver(headless: bool = True, chromedriver_path: str = None) -> webdriver.Chrome:
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1366,768")

    if chromedriver_path:
        service = Service(executable_path=chromedriver_path)
        return webdriver.Chrome(service=service, options=options)
    # Falls back to Selenium Manager auto-resolving the right driver.
    return webdriver.Chrome(options=options)


def _save_cookies(driver):
    try:
        with open(COOKIE_PATH, "wb") as f:
            pickle.dump(driver.get_cookies(), f)
    except OSError:
        logger.warning("Could not persist session cookies to disk")


def _load_cookies(driver) -> bool:
    if not os.path.exists(COOKIE_PATH):
        return False
    try:
        with open(COOKIE_PATH, "rb") as f:
            cookies = pickle.load(f)
        for cookie in cookies:
            cookie.pop("sameSite", None)  # selenium is picky about this key sometimes
            try:
                driver.add_cookie(cookie)
            except Exception:
                continue
        return True
    except (OSError, pickle.PickleError):
        return False


def login(driver, login_url: str, username: str, password: str, timeout: int = 20) -> bool:
    """
    Logs in to Havloc. Tries cookie-based session restore first;
    falls back to a fresh username/password login if that fails.
    Returns True on success, False otherwise.
    """
    if not username or not password:
        raise ValueError(
            "HAVLOC_USERNAME / HAVLOC_PASSWORD are not set. "
            "Set them as environment variables — never hardcode credentials."
        )

    driver.get(login_url)

    # Try restoring a previous session via cookies first.
    if _load_cookies(driver):
        driver.refresh()
        if _is_logged_in(driver, timeout=5):
            logger.info("Restored existing Havloc session from saved cookies.")
            return True
        logger.info("Saved session expired or invalid, falling back to fresh login.")
        driver.get(login_url)

    try:
        wait = WebDriverWait(driver, timeout)
        username_field = wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, SELECTORS["login"]["username_field"])
            )
        )
        password_field = driver.find_element(
            By.CSS_SELECTOR, SELECTORS["login"]["password_field"]
        )

        username_field.clear()
        username_field.send_keys(username)
        password_field.clear()
        password_field.send_keys(password)

        submit_button = driver.find_element(
            By.CSS_SELECTOR, SELECTORS["login"]["submit_button"]
        )
        submit_button.click()

        logged_in = _is_logged_in(driver, timeout=timeout)
        if logged_in:
            _save_cookies(driver)
            logger.info("Logged in to Havloc successfully.")
        else:
            logger.error("Login submitted but success indicator not found. Check selectors/credentials.")
        return logged_in

    except TimeoutException:
        logger.error("Timed out waiting for Havloc login form. Selectors may be outdated.")
        return False
    except NoSuchElementException as e:
        logger.error("Login form element not found: %s. Update SELECTORS['login'].", e)
        return False


def _is_logged_in(driver, timeout: int = 10) -> bool:
    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, SELECTORS["login"]["success_indicator"])
            )
        )
        return True
    except TimeoutException:
        return False


def scrape_jobs(driver, jobs_url: str, timeout: int = 20) -> list[dict]:
    """
    Navigates to the jobs listing page and extracts all job postings.
    Returns a list of dicts matching the Job model's fields.
    """
    driver.get(jobs_url)

    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, SELECTORS["jobs_list"]["job_card"])
            )
        )
    except TimeoutException:
        logger.error(
            "No job cards found on the jobs page within timeout. "
            "The page may use lazy-loading/pagination, or SELECTORS['jobs_list']['job_card'] "
            "may be wrong — inspect the live DOM and update it."
        )
        return []

    # Hand off to BeautifulSoup for parsing once the page is rendered —
    # easier to iterate/extract than chaining Selenium finds.
    soup = BeautifulSoup(driver.page_source, "html.parser")
    cards = soup.select(SELECTORS["jobs_list"]["job_card"])

    jobs = []
    for card in cards:
        try:
            job = _parse_job_card(card)
            if job:
                jobs.append(job)
        except Exception:
            logger.exception("Failed to parse a job card; skipping it.")
            continue

    logger.info("Scraped %d job postings from Havloc.", len(jobs))
    return jobs


def _parse_job_card(card) -> dict | None:
    sel = SELECTORS["jobs_list"]

    def _text(selector):
        el = card.select_one(selector)
        return el.get_text(strip=True) if el else None

    company_name = _text(sel["company_name"])
    role = _text(sel["role"])
    if not company_name or not role:
        # Can't build a meaningful record without at least these two.
        return None

    description = _text(sel["description"])
    eligibility = _text(sel["eligibility"])
    deadline_raw = _text(sel["deadline"])
    deadline = _parse_deadline(deadline_raw)

    apply_el = card.select_one(sel["apply_link"])
    apply_link = apply_el.get("href") if apply_el else None

    source_job_id = card.get(sel["job_id_attr"]) or f"{company_name}|{role}|{deadline_raw}"

    return {
        "company_name": company_name,
        "role": role,
        "description": description,
        "eligibility": eligibility,
        "deadline": deadline,
        "apply_link": apply_link,
        "source_job_id": source_job_id,
    }


def _parse_deadline(raw: str):
    """
    Attempts a handful of common date formats. Extend this list once you
    see the real format Havloc uses (check a sample card's deadline text).
    """
    if not raw:
        return None

    formats = [
        "%d-%b-%Y",       # 25-Jun-2026
        "%d-%b-%Y %H:%M", # 25-Jun-2026 23:59
        "%d/%m/%Y",
        "%Y-%m-%d",
        "%B %d, %Y",      # June 25, 2026
    ]
    cleaned = raw.replace("Last date:", "").replace("Deadline:", "").strip()
    for fmt in formats:
        try:
            return datetime.strptime(cleaned, fmt)
        except ValueError:
            continue

    logger.warning("Could not parse deadline string '%s' with known formats.", raw)
    return None


def save_jobs(scraped_jobs: list[dict]) -> list:
    """
    Persists scraped jobs to the database, skipping ones that already exist
    (matched by source_job_id). Returns the list of newly created Job objects.
    Must be called inside a Flask app context (uses db.session).
    """
    from app.extensions import db
    from app.models.job import Job

    new_jobs = []
    for job_data in scraped_jobs:
        existing = Job.query.filter_by(source_job_id=job_data["source_job_id"]).first()
        if existing:
            continue

        job = Job(
            company_name=job_data["company_name"],
            role=job_data["role"],
            description=job_data.get("description"),
            eligibility=job_data.get("eligibility"),
            deadline=job_data.get("deadline"),
            apply_link=job_data.get("apply_link"),
            source_job_id=job_data["source_job_id"],
            status="open",
        )
        db.session.add(job)
        new_jobs.append(job)

    if new_jobs:
        db.session.commit()
        logger.info("Saved %d new jobs to the database.", len(new_jobs))
    return new_jobs


def check_new_jobs(app) -> list:
    """
    Full pipeline: login -> scrape -> save -> return newly inserted jobs.
    Must be run inside a Flask app context (pass the app and call within
    `with app.app_context():` from the caller, or call this from a context
    that already has one active — see scraper/scheduler.py for usage).
    """
    config = app.config
    driver = _build_driver(
        headless=config.get("SELENIUM_HEADLESS", True),
        chromedriver_path=config.get("CHROMEDRIVER_PATH"),
    )

    try:
        success = login(
            driver,
            login_url=config["HAVLOC_LOGIN_URL"],
            username=config["HAVLOC_USERNAME"],
            password=config["HAVLOC_PASSWORD"],
        )
        if not success:
            logger.error("Aborting scrape: login failed.")
            return []

        scraped = scrape_jobs(driver, jobs_url=config["HAVLOC_JOBS_URL"])
        if not scraped:
            return []

        new_jobs = save_jobs(scraped)
        return new_jobs
    finally:
        driver.quit()


def send_notifications(app, new_jobs: list):
    """
    Notifies all users with a CGPA/department/year on file about each new
    job (Core Feature 1). Eligibility filtering happens per-user so people
    aren't spammed about jobs they can't apply to.
    """
    from app.models.user import User
    from app.services.eligibility import is_eligible
    from app.services.notifier import notify_user, format_new_job_message

    users = User.query.all()
    for job in new_jobs:
        message = format_new_job_message(job)
        for user in users:
            elig = is_eligible(user, job)
            if elig["eligible"]:
                notify_user(
                    user,
                    notification_type="new_job",
                    message=message,
                    job=job,
                    subject=f"New Job Alert: {job.company_name}",
                )
    logger.info("Sent new-job notifications for %d jobs.", len(new_jobs))
