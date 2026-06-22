# 🎓 Placement Assistant

A full-stack web app that monitors a college placement portal (Havloc),
tracks job postings, checks eligibility, manages applications, and uses
AI to summarize job descriptions and score resume fit against them.

**Repo:** https://github.com/Madhan-oss/Placement-assistant-AI

---

## ✨ Features

| # | Feature | Where it lives |
|---|---------|-----------------|
| 1 | New Job Detection (hourly scrape) | `backend/app/scraper/` |
| 2 | Deadline Reminders (3d / 1d / day-of) | `backend/app/scraper/scheduler.py` |
| 3 | Eligibility Checker (CGPA/dept/year) | `backend/app/services/eligibility.py` |
| 4 | Placement Dashboard (stats + charts) | `frontend/src/pages/Dashboard.jsx` |
| 5 | AI Job Summary | `backend/app/services/ai_service.py` |
| 6 | Resume Match Score | `backend/app/services/ai_service.py` |
| 7 | Application Tracker (Kanban-style) | `frontend/src/pages/ApplicationTracker.jsx` |
| 8 | Telegram Bot (optional) | `backend/app/telegram_bot.py` |
| 9 | Search & Filter | `frontend/src/pages/JobListings.jsx` |
| 10 | Weekly Placement Report | `backend/app/scraper/scheduler.py` |

## 🧱 Tech Stack

- **Frontend:** React + Vite, React Router, Tailwind CSS, Chart.js, Axios
- **Backend:** Flask, Flask-JWT-Extended, SQLAlchemy, APScheduler
- **Scraper:** Selenium + BeautifulSoup
- **Database:** PostgreSQL (via [Neon](https://neon.tech), free tier)
- **AI:** OpenAI API
- **Notifications:** Email (SMTP) + in-app; Telegram bot optional

---

## ⚠️ Before you run this

`backend/app/scraper/havloc_scraper.py` ships with **placeholder CSS
selectors**. They will not pull real data until you:

1. Log in to Havloc in your browser → right-click a login field → Inspect.
2. Update the `SELECTORS` dict at the top of `havloc_scraper.py` with the
   real `id`/`class` values.
3. Check the deadline date format Havloc uses and extend
   `_parse_deadline()` if it doesn't match the formats already listed.

Everything else (auth, dashboard, AI features, applications, frontend) is
fully runnable once you add your own credentials/API keys below.

---

## 🚀 Run It Locally

### 1. Clone your repo

```bash
git clone https://github.com/Madhan-oss/Placement-assistant-AI.git
cd Placement-assistant-AI
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # fill in DATABASE_URL, OPENAI_API_KEY, etc.
python init_db.py               # creates tables
python run.py                   # → http://localhost:5000
```

### 3. Frontend (new terminal)

```bash
cd frontend
npm install
cp .env.example .env            # set VITE_API_BASE_URL=http://localhost:5000/api
npm run dev                     # → http://localhost:5173
```

### Or with Docker (runs DB + backend + frontend together)

```bash
cp backend/.env.example backend/.env   # fill in real values first
docker compose up --build
```

---

## ☁️ Deploy for Free

This project is designed to run on **$0/month**:

| Layer | Service | Why |
|---|---|---|
| Database | **Neon** | Free Postgres that doesn't auto-delete |
| Backend API | **Render** (free Web Service) | Free Flask hosting |
| Frontend | **Vercel** | Free static/SPA hosting |
| Scraper | **GitHub Actions** | Free cron (2,000 min/month); runs Selenium since Render's free tier can't |

Full walkthrough with exact env vars: **[`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md)**
API reference: **[`docs/API.md`](docs/API.md)**

---

## 📁 Project Structure

```
Placement-assistant-AI/
├── .github/workflows/        # scrape.yml (hourly), reminders.yml (daily/weekly)
├── backend/
│   ├── app/
│   │   ├── models/           # User, Job, Application, Notification
│   │   ├── routes/           # auth, jobs, applications, dashboard,
│   │   │                     # resume, ai, notifications, scraper_ingest, triggers
│   │   ├── services/         # eligibility, ai_service, notifier, resume_parser
│   │   ├── scraper/          # havloc_scraper.py, scheduler.py, run_external_scrape.py
│   │   ├── utils/            # decorators.py
│   │   ├── telegram_bot.py
│   │   ├── config.py
│   │   └── extensions.py
│   ├── migrations/schema.sql
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   ├── run.py
│   └── init_db.py
├── frontend/
│   ├── src/
│   │   ├── pages/             # Login, Dashboard, JobListings, JobDetails,
│   │   │                      # ResumeAnalysis, ApplicationTracker, Profile, NotificationCenter
│   │   ├── components/        # Sidebar, Navbar, JobCard, Charts, Skeletons
│   │   └── context/           # AuthContext, ThemeContext
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docs/
│   ├── API.md
│   └── DEPLOYMENT.md
├── docker-compose.yml
└── README.md
```

---

## 🔐 Security Notes

- Passwords hashed with Werkzeug (PBKDF2) — never stored in plaintext.
- JWT access (12h) + refresh (30d) tokens, with auto-refresh on the frontend.
- All credentials (Havloc, OpenAI, SMTP, DB) come from environment
  variables only — `.env` is git-ignored, never commit real secrets.
- File uploads restricted to `.pdf`/`.docx`, 8MB max, validated by parsing.
- Per-route rate limiting (stricter on auth + AI endpoints).

## 📌 Known Limitations

- Scraper selectors are placeholders — see warning above.
- Telegram bot needs an always-on process; not included in the free
  deployment plan (email + in-app notifications cover this instead).
- No automated test suite yet — `services/eligibility.py` and the auth
  routes are the easiest place to start adding `pytest` coverage.

## 📄 License

MIT — see [`LICENSE`](LICENSE).
