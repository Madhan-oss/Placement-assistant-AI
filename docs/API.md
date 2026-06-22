# Placement Assistant — API Documentation

Base URL (local): `http://localhost:5000/api`

All endpoints except `/auth/register` and `/auth/login` require a JWT
in the `Authorization: Bearer <token>` header.

---

## Auth

### POST `/auth/register`
Body: `{ name, email, password, cgpa?, department?, year? }`
Returns: `{ user, access_token, refresh_token }` — 201 Created

### POST `/auth/login`
Body: `{ email, password }`
Returns: `{ user, access_token, refresh_token }`

### POST `/auth/refresh`
Header: `Authorization: Bearer <refresh_token>`
Returns: `{ access_token }`

### GET `/auth/me`
Returns: `{ user }`

### PUT `/auth/me`
Body: any of `{ name, cgpa, department, year, telegram_chat_id }`
Returns: `{ user }`

---

## Jobs

### GET `/jobs`
Query params: `company, role, status, search, eligible_only, applied, sort, page, per_page`
Returns: `{ jobs: [...], page, per_page, total, pages }`

Each job includes `eligibility_check: { eligible, reasons }` and
`application_status` for the current user.

### GET `/jobs/:id`
Returns: `{ job }` (includes AI summary fields if generated)

### GET `/jobs/upcoming-deadlines?days=7`
Returns: `{ jobs: [...] }`

---

## Applications

### GET `/applications`
Query params: `status`
Returns: `{ applications: [...] }`

### POST `/applications/:job_id`
Body: `{ application_status, notes? }`
Valid statuses: `not_applied, applied, interview_scheduled, selected, rejected`
Creates or updates the current user's application for that job.

### DELETE `/applications/:application_id`
Removes an application record.

---

## Dashboard

### GET `/dashboard/stats`
Returns: `{ total_jobs, eligible_jobs, applied_jobs, upcoming_deadlines }`

### GET `/dashboard/charts/applications-per-month`
### GET `/dashboard/charts/jobs-by-company`
### GET `/dashboard/charts/jobs-by-status`
### GET `/dashboard/recent-jobs`

---

## Resume

### POST `/resume/upload`
Multipart form-data field: `resume` (`.pdf` or `.docx`, max 8MB)
Returns: `{ message, resume_path }`

### GET `/resume/text`
Returns extracted plain text of the current user's stored resume.

---

## AI (OpenAI-backed)

### POST `/ai/jobs/:job_id/summarize?force_refresh=false`
Returns: `{ summary, skills: [...], rounds: [...], important_dates: [...], cached }`
Result is cached on the Job row after first generation.

### POST `/ai/resume-match/:job_id`
Returns: `{ match_score, matching_skills: [...], missing_skills: [...], suggestions: [...] }`
Requires a resume to already be uploaded.

Both AI endpoints return `503` if `OPENAI_API_KEY` is not configured, and
`502` if the OpenAI call fails or returns malformed output.

---

## Notifications

### GET `/notifications?unread_only=false`
Returns: `{ notifications: [...] }`

### POST `/notifications/:id/read`
### POST `/notifications/read-all`

---

## Misc

### GET `/health`
Liveness check, returns `{ status: "ok" }`. No auth required.

---

## Internal automation endpoints (free-tier hosting)

These don't use JWT — they're protected by a shared secret header instead,
since they're called by GitHub Actions, not logged-in users. Set
`INTERNAL_API_KEY` in the backend's environment, and send the same value
in the `X-Internal-Key` header.

### GET `/scraper/ping`
Wakes a sleeping free-tier Render instance and confirms the key is valid.

### POST `/scraper/ingest`
Body: `{ "jobs": [ { company_name, role, description, eligibility, deadline, apply_link, source_job_id }, ... ] }`
Saves new jobs (deduped by `source_job_id`) and sends new-job notifications
to eligible users. Returns `{ received, new_jobs, notifications_sent }`.

### POST `/triggers/deadline-reminders`
Runs the same logic as the in-process scheduler's daily reminder job.

### POST `/triggers/weekly-report`
Runs the same logic as the in-process scheduler's weekly report job.

---

## Rate Limits

- `/auth/register`: 10/hour per IP
- `/auth/login`: 20/hour per IP
- `/ai/*`: 30/hour per IP
- All other endpoints: 200/hour per IP (global default)

## Error format

```json
{ "error": "Human-readable message" }
```
