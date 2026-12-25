"""
Newton AI Agent — FastAPI application entry point.

Start with:
    uvicorn app.main:app --reload        # development
    uvicorn app.main:app --host 0.0.0.0  # production
"""
from __future__ import annotations

import os
import sys

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

# ── Logging setup (before any other imports that might log) ───────────────────
os.makedirs("logs", exist_ok=True)

logger.remove()
logger.add(
    sys.stdout,
    colorize=True,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
)
logger.add(
    "logs/app.log",
    rotation="1 day",
    retention="7 days",
    enqueue=True,
)

# ── App ───────────────────────────────────────────────────────────────────────
from app.config import ENVIRONMENT, SUPABASE_KEY, SUPABASE_URL  # noqa: E402 — after logger setup

app = FastAPI(
    title="Newton AI Agent",
    version="1.0.0",
    description="Backend API for the Newton School AI Agent Chrome extension",
    docs_url="/docs" if ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if ENVIRONMENT != "production" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # covers chrome-extension://* and all web origins
    allow_credentials=False,   # must be False when allow_origins="*"
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
configured = bool(SUPABASE_URL and SUPABASE_KEY and os.getenv("AES_SECRET_KEY"))
if configured:
    from app.routes.solve import router as solve_router

    app.include_router(solve_router)
else:
    @app.post("/solve", include_in_schema=False)
    def unavailable():
        raise HTTPException(status_code=503, detail="Backend configuration is incomplete")

# ── Root routes ───────────────────────────────────────────────────────────────

@app.get("/", tags=["meta"])
def root():
    return {"status": "Newton AI Agent running", "version": "1.0.0"}


@app.get("/health", tags=["meta"])
def health():
    if not configured:
        raise HTTPException(status_code=503, detail="Backend configuration is incomplete")
    return {"status": "ok"}


# ── Startup log ───────────────────────────────────────────────────────────────

@app.on_event("startup")
async def on_startup():
    logger.info(f"Newton AI Agent started — environment={ENVIRONMENT}")