"""
app/main.py
===========
FastAPI application factory.

- Registers all routers under /api/v1
- Configures CORS for the React dev server
- Loads ML models at startup (lifespan event)
- Adds global exception handlers
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1_new.endpoints import auth, loans, metrics
from app.core.config import settings
from app.ml.predictor import predictor


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Load ML models once at server startup, unload on shutdown."""
    print("🚀  Starting CreditScore Pro API …")
    try:
        predictor.load()
        print("✅  ML models loaded successfully.")
    except FileNotFoundError as exc:
        print(f"⚠️   {exc}")
        print("    Run `python -m app.ml.train` to train models first.")
    yield
    print("👋  Shutting down.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Production-ready credit scoring API with SHAP explainability.",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# ── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────────────────
PREFIX = "/api/v1"
app.include_router(auth.router,    prefix=PREFIX)
app.include_router(loans.router,   prefix=PREFIX)
app.include_router(metrics.router, prefix=PREFIX)


# ── Health check ───────────────────────────────────────────────────────────
@app.get("/api/health", tags=["Health"])
async def health():
    return {
        "status": "ok",
        "app":    settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# ── Global exception handler ───────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    if settings.DEBUG:
        raise exc
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )
