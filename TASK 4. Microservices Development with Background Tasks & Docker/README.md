# FastAPI Background Notification Service

A beginner-friendly FastAPI microservice that accepts notification requests and schedules a simulated email using `BackgroundTasks`. Uvicorn serves the API.

## Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open <http://localhost:8000/docs> for the interactive API documentation.

## API

- `GET /health` — basic health check.
- `POST /notifications` — accepts JSON, returns `202 Accepted`, and schedules a simulated email.

Example request:

```bash
curl -i http://localhost:8000/notifications \\
  -H 'Content-Type: application/json' \\
  -d '{"email":"person@example.com","message":"Your report is ready."}'
```

The simulated send is logged by the server after the response is returned. Invalid email addresses or messages produce a `422` validation response. The endpoint limits each client IP to 10 requests per 60 seconds by default; exceeded requests receive `429 Too Many Requests` and a `Retry-After` header.

Configure the limiter with `RATE_LIMIT_REQUESTS` and `RATE_LIMIT_WINDOW_SECONDS`. Set `LOG_LEVEL` to control logging. In-memory limits apply to one process only, so use a shared rate-limit store (such as Redis) for multiple workers or replicas.

## Run with Docker

```bash
docker build -t background-notification-service .
docker run --rm -p 8000:8000 background-notification-service
```

Optional runtime settings:

```bash
docker run --rm -p 8000:8000 \\
  -e RATE_LIMIT_REQUESTS=20 \\
  -e RATE_LIMIT_WINDOW_SECONDS=60 \\
  -e WEB_CONCURRENCY=1 \\
  background-notification-service
```

The image uses a slim Python base, runs as a non-root user, includes a health check, and starts Uvicorn bound to `0.0.0.0`.

## Production note

FastAPI background tasks run in the API process; they are useful for short, best-effort work, but are not a durable queue. For important or lengthy email delivery, use a task queue (for example Celery or RQ) and a real email provider. Add authentication and a shared rate limiter before exposing this demo publicly.
