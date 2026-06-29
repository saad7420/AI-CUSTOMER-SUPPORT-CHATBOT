import time
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import Base, engine
from app import models                      # noqa: F401  (registers models with Base)
from app.routers import chat


Base.metadata.create_all(bind=engine)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="AI Customer Support Platform",
    description=(
        "Production-ready customer support chatbot.\n\n"
        "**Endpoints**\n"
        "- `POST /api/v1/sessions` – start a session\n"
        "- `POST /api/v1/sessions/{id}/messages` – send a message\n"
        "- `GET  /api/v1/sessions/{id}/history`  – fetch history\n"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Rate-limit store ──────────────────────────────────────────────────────────
_requests: dict[str, list[float]] = {}

RATE_LIMIT = 60          # max requests
RATE_WINDOW = 60.0       # per N seconds


@app.middleware("http")
async def logging_rate_limit(request: Request, call_next):

    ip = request.client.host
    now = time.time()

    _requests.setdefault(ip, [])
    _requests[ip] = [t for t in _requests[ip] if now - t < RATE_WINDOW]

    if len(_requests[ip]) >= RATE_LIMIT:
        logger.warning("Rate limit exceeded for %s", ip)
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Max 60 requests per minute."},
        )

    _requests[ip].append(now)
    logger.info("%s %s  [ip=%s]", request.method, request.url.path, ip)

    response = await call_next(request)
    return response


# ── Router ────────────────────────────────────────────────────────────────────
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])


@app.get("/", tags=["Health"])
def health():
    return {"status": "running", "version": "1.0.0"}
