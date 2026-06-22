# Free-Tier Deployment Guide

This is the actual step-by-step to get Placement Assistant live online at
**$0/month**, using:

- **Neon** — free PostgreSQL (doesn't expire, unlike Render's free DB)
- **Render** — free Flask backend (Web Service)
- **Vercel** — free React frontend
- **GitHub Actions** — free cron jobs that run the Selenium scraper and
  trigger reminders (replaces the in-process scheduler, since free
  Render web services can't run Chrome/Selenium and sleep after 15 min idle)

```
 ┌─────────────┐        ┌──────────────────┐        ┌────────────┐
 │   Vercel     │  --->  │  Render (Flask)   │  --->  │    Neon     │
 │  (frontend)  │ axios  │   /api/* routes   │  SQL   │ (Postgres)  │
 └─────────────┘        └──────────────────┘        └────────────┘
                                  ▲
                                  │ HTTPS (X-Internal-Key header)
                          ┌───────┴────────┐
                          │ GitHub Actions │
                          │  cron jobs:     │
                          │  - scrape.yml   │ (hourly, runs Selenium)
                          │  - reminders.yml│ (daily/weekly, just curl)
                          └────────────────┘
```

Telegram bot is intentionally **not deployed** in this plan (long-polling
needs an always-on process, which has no good free option). You still get
in-app notifications + email. Re-add the bot later on a paid host or your
own machine if you want it.

---

## Step 1 — Database: Neon (free, never expires)

1. Go to neon.tech → sign up (no credit card needed) → New Project.
2. Copy the connection string shown (format: `postgresql://user:pass@host/dbname?sslmode=require`).
3. From your machine, run the schema against it:
   ```bash
   psql "<your-neon-connection-string>" -f backend/migrations/schema.sql
   ```
   (If you don't have `psql` installed locally, instead run
   `python backend/init_db.py` with `DATABASE_URL` set to the Neon string —
   it uses SQLAlchemy's `create_all()` which needs no extra tools.)

Keep this connection string — you'll paste it into Render as `DATABASE_URL`.

---

## Step 2 — Push your code to GitHub

```bash
cd placement-assistant
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

`.gitignore` already excludes `.env` files, so secrets won't be committed.

---

## Step 3 — Backend: Render free Web Service

1. render.com → New → Web Service → connect your GitHub repo.
2. Root directory: `backend`
3. Runtime: Python 3
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn --bind 0.0.0.0:$PORT run:app`
6. Instance type: **Free**
7. Environment variables (Render dashboard → Environment):

   | Key | Value |
   |---|---|
   | `SECRET_KEY` | random string (`python -c "import secrets;print(secrets.token_hex(32))"`) |
   | `JWT_SECRET_KEY` | another random string, different from above |
   | `DATABASE_URL` | your Neon connection string from Step 1 |
   | `FLASK_ENV` | `production` |
   | `SCHEDULER_ENABLED` | `false` (leave unset — this is already the default) |
   | `INTERNAL_API_KEY` | another random string — GitHub Actions will use this too |
   | `OPENAI_API_KEY` | your OpenAI key (for AI features) |
   | `OPENAI_MODEL` | `gpt-4o-mini` |
   | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL` | your email provider's SMTP creds (Gmail App Password works) |
   | `FRONTEND_URL` | `https://<your-app>.vercel.app` (add after Step 4; you can update this later) |

8. Deploy. Once live, note your backend URL, e.g.
   `https://placement-assistant-api.onrender.com`.
9. Test it: `curl https://<your-backend>.onrender.com/api/health` should
   return `{"status": "ok"}`.

**Free tier behavior to expect:** the service sleeps after 15 minutes with
no traffic, and the next request takes 30–60 seconds to wake it up. This
is fine for a personal project — your GitHub Actions scraper run will
just take a bit longer on the `ping` step.

---

## Step 4 — Frontend: Vercel

1. vercel.com → New Project → import the same GitHub repo.
2. Root directory: `frontend`
3. Framework preset: Vite (auto-detected)
4. Environment variable: `VITE_API_BASE_URL` = `https://<your-backend>.onrender.com/api`
5. Deploy. Note the resulting URL, e.g. `https://placement-assistant.vercel.app`.
6. Go back to Render → Environment → set `FRONTEND_URL` to this Vercel URL
   → save (Render auto-redeploys).

---

## Step 5 — GitHub Actions secrets (for the scraper + reminders)

Repo → Settings → Secrets and variables → Actions → New repository secret.
Add each of these:

| Secret name | Value |
|---|---|
| `HAVLOC_USERNAME` | your portal username |
| `HAVLOC_PASSWORD` | your portal password |
| `HAVLOC_LOGIN_URL` | Havloc's login page URL |
| `HAVLOC_JOBS_URL` | Havloc's job listings page URL |
| `BACKEND_API_URL` | `https://<your-backend>.onrender.com/api` |
| `INTERNAL_API_KEY` | the exact same value you set on Render in Step 3 |

The two workflows are already in `.github/workflows/`:
- `scrape.yml` — runs hourly, does the Selenium scrape, POSTs to `/api/scraper/ingest`
- `reminders.yml` — runs daily + weekly, just `curl`s the trigger endpoints

You can test either immediately without waiting for the schedule: repo →
Actions tab → select the workflow → "Run workflow".

**Before this actually works**, you still need to fix the placeholder CSS
selectors in `backend/app/scraper/havloc_scraper.py` to match the real
Havloc DOM (see the `SELECTORS` dict and `# TODO: VERIFY SELECTOR` comments).

---

## Step 6 — Verify end to end

1. Open your Vercel URL, register an account, fill in CGPA/department/year.
2. Manually trigger the `scrape.yml` workflow from the Actions tab.
3. Check the workflow logs — it should report `X new, Y notifications sent`.
4. Refresh Job Listings on the frontend — new jobs should appear.
5. Set `OPENAI_API_KEY` on Render and try "Generate" on a job's AI Summary.
6. Upload a resume and try the Resume Match Score feature.

---

## What's running where (summary)

| Component | Host | Cost | Caveat |
|---|---|---|---|
| PostgreSQL | Neon | Free forever | 512MB cap, pauses compute after inactivity (auto-wakes) |
| Flask API | Render | Free forever | Sleeps after 15 min idle; 30–60s cold start |
| React app | Vercel | Free forever | No sleep, fast |
| Scraper | GitHub Actions | Free (2,000 min/mo) | Runs ~1–2 min/hour — well under budget |
| Reminders/report | GitHub Actions | Free | Just HTTP calls, negligible runtime |
| Telegram bot | Not deployed | — | Needs an always-on process; add later if desired |

## Upgrading later

If you outgrow free tiers: Render Starter ($7/mo) removes sleep/cold-start
and lets you run an always-on background worker if you want the
APScheduler/Telegram-bot approach instead of GitHub Actions.
