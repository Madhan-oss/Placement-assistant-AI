FROM python:3.11-slim

# Selenium needs Chrome + its dependencies. This adds real image weight,
# so the scraper is run as a separate Render Background Worker/Cron Job
# rather than inside the always-on web service in production — see
# docs/DEPLOYMENT.md. This Dockerfile still supports running everything
# in one container for local dev / docker-compose.
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget gnupg unzip curl \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update && apt-get install -y --no-install-recommends google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "120", "run:app"]
