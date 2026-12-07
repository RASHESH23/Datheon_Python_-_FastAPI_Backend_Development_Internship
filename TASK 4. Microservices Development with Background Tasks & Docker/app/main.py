"""A small FastAPI service that queues simulated email notifications."""

import logging
import os
import time
from collections import defaultdict
from threading import Lock
from typing import Annotated

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request, Response, status
from pydantic import BaseModel, EmailStr, Field

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("notification_service")

RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "10"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))

app = FastAPI(
    title="Background Notification Service",
    description="Accepts notification requests and simulates sending email in a background task.",
    version="1.0.0",
)

# In-memory fixed-window limiter. Suitable for one process/instance and demos;
# use a shared store (for example Redis) when deploying multiple workers/replicas.
_request_times: dict[str, list[float]] = defaultdict(list)
_rate_limit_lock = Lock()


class NotificationRequest(BaseModel):
    email: EmailStr
    message: Annotated[str, Field(min_length=1, max_length=1000)]


class NotificationAccepted(BaseModel):
    detail: str
    email: EmailStr


def check_rate_limit(client_key: str) -> int | None:
    """Return retry-after seconds if limited; otherwise record this request."""
    now = time.monotonic()
    cutoff = now - RATE_LIMIT_WINDOW_SECONDS
    with _rate_limit_lock:
        recent = [timestamp for timestamp in _request_times[client_key] if timestamp > cutoff]
        if len(recent) >= RATE_LIMIT_REQUESTS:
            _request_times[client_key] = recent
            return max(1, int(recent[0] + RATE_LIMIT_WINDOW_SECONDS - now + 0.999))
        recent.append(now)
        _request_times[client_key] = recent
    return None


def send_simulated_email(email: str, message: str) -> None:
    """Simulate a slow external email provider call; runs after the response."""
    try:
        logger.info("Simulated email sent to %s: %s", email, message)
    except Exception:
        # Background-task failures cannot change a response already sent.
        logger.exception("Failed to process simulated email for %s", email)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/notifications",
    response_model=NotificationAccepted,
    status_code=status.HTTP_202_ACCEPTED,
    tags=["notifications"],
)
def create_notification(
    payload: NotificationRequest,
    background_tasks: BackgroundTasks,
    request: Request,
    response: Response,
) -> NotificationAccepted:
    """Accept a request and schedule its simulated email as a background task."""
    client_key = request.client.host if request.client else "unknown"
    retry_after = check_rate_limit(client_key)
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    background_tasks.add_task(send_simulated_email, payload.email, payload.message)
    response.headers["X-RateLimit-Limit"] = str(RATE_LIMIT_REQUESTS)
    response.headers["X-RateLimit-Remaining"] = str(
        max(0, RATE_LIMIT_REQUESTS - len(_request_times[client_key]))
    )
    return NotificationAccepted(detail="Notification accepted for background processing.", email=payload.email)


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception) -> Response:
    """Log unexpected failures without exposing internal details to clients."""
    logger.exception("Unhandled error for %s %s", request.method, request.url.path, exc_info=exc)
    return Response(
        content='{"detail":"Internal server error."}',
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        media_type="application/json",
    )
