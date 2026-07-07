from fastapi import FastAPI, Request
from fastapi.responses import Response
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from collections import deque
from datetime import datetime, timezone
import time
import uuid

app = FastAPI()

# -----------------------------
# Startup time
# -----------------------------
start_time = time.time()

# -----------------------------
# Prometheus Counter
# -----------------------------
REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP requests received"
)

# -----------------------------
# Store recent logs
# -----------------------------
logs = deque(maxlen=100)


# -----------------------------
# Middleware
# Runs for EVERY request
# -----------------------------
@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Increment Prometheus counter
    REQUEST_COUNTER.inc()

    # Generate unique request ID
    request_id = str(uuid.uuid4())

    # Process request
    response = await call_next(request)

    # Store structured JSON log
    logs.append({
        "level": "INFO",
        "ts": datetime.now(timezone.utc).isoformat(),
        "path": request.url.path,
        "request_id": request_id
    })

    return response


# -----------------------------
# Work Endpoint
# -----------------------------
@app.get("/work")
def work(n: int):
    """
    Example:
    /work?n=5
    """

    # Simulate doing K units of work
    for _ in range(n):
        pass

    return {
        "email": "23f2004096@ds.study.iitm.ac.in",
        "done": n
    }


# -----------------------------
# Prometheus Metrics Endpoint
# -----------------------------
@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


# -----------------------------
# Health Check Endpoint
# -----------------------------
@app.get("/healthz")
def health():
    uptime = time.time() - start_time

    return {
        "status": "ok",
        "uptime_s": uptime
    }


# -----------------------------
# Tail Logs Endpoint
# -----------------------------
@app.get("/logs/tail")
def tail(limit: int = 10):
    """
    Returns last N log entries.

    Example:
    /logs/tail?limit=5
    """

    limit = max(1, limit)

    return list(logs)[-limit:]


# -----------------------------
# Root Endpoint (optional)
# -----------------------------
@app.get("/")
def root():
    return {
        "message": "Production Observability API is running."
    }