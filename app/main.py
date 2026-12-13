"""NyayaSathi: AI case analysis for Indian advocates. FastAPI entry point."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR, get_settings
from .database import init_db
from .proxy import configure_outbound_proxy
from .routers import auth, matters, pages, trial

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
settings = get_settings()

if settings.environment == "production" and settings.secret_key.startswith("change-me"):
    raise RuntimeError("Set a strong SECRET_KEY before running in production.")

# Before any AI client is created: route outbound calls through PythonAnywhere's proxy when running there.
OUTBOUND_PROXY = configure_outbound_proxy(settings.outbound_proxy)

# Prepare storage at import time (idempotent). WSGI adapters such as a2wsgi don't run ASGI lifespan events.
init_db()
settings.upload_dir.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.demo_mode:
        logging.getLogger("nyayasathi").warning("DEMO MODE: no GEMINI_API_KEY, GROQ_API_KEY or ANTHROPIC_API_KEY set; analyses return a fixed sample.")
    yield


app = FastAPI(
    lifespan=lifespan,
    title=f"{settings.app_name} API",
    version="0.1.0",
    description="Two-sided, cited case analysis for Indian criminal matters (BNS/BNSS/BSA).",
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "microphone=(self), camera=()")
    return response


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):  # pragma: no cover
    logging.getLogger("nyayasathi").exception("Unhandled error on %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Something went wrong on our side. Please try again."})


@app.get("/healthz", include_in_schema=False)
def healthz():
    return {"status": "ok", "demo_mode": settings.demo_mode, "provider": settings.provider,
            "analysis_model": settings.model_for("analysis"), "fallback": settings.fallback_provider,
            "outbound_proxy": bool(OUTBOUND_PROXY),
            "fallback_model": settings.model_for_provider(settings.fallback_provider, "analysis")
            if settings.fallback_provider != "none" else None}


app.mount("/static", StaticFiles(directory=str(BASE_DIR / "app" / "static")), name="static")
app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(matters.router)
app.include_router(trial.pages)
app.include_router(trial.api)
