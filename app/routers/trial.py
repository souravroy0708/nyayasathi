"""Public pages: the fixed sample analysis and the one-per-IP free trial (no account)."""
import re

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import TrialRun
from ..security import RateLimiter, require_same_origin_header
from ..services import trial as trial_service
from ..services.sample_case import SAMPLE_AS_OF, SAMPLE_INPUT, sample_analysis
from .pages import _ctx, templates

settings = get_settings()
pages = APIRouter(include_in_schema=False)
api = APIRouter(prefix="/api", tags=["trial"], dependencies=[Depends(require_same_origin_header)])
trial_limiter = RateLimiter(max_calls=4, per_seconds=60)

INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
    "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
]


def client_ip(request: Request) -> str:
    # uvicorn runs with --proxy-headers, so request.client is the visitor, not PythonAnywhere's front end.
    return request.client.host if request.client else "unknown"


@pages.get("/sample")
def sample_page(request: Request):
    output, verification = sample_analysis()
    return templates.TemplateResponse(request, "sample.html", {
        **_ctx(request), "case": SAMPLE_INPUT, "o": output, "ver": verification, "side": SAMPLE_INPUT["side"],
        "as_of": SAMPLE_AS_OF, "model_label": "Sample prepared for demonstration",
    })


@pages.get("/try")
def try_page(request: Request):
    return templates.TemplateResponse(request, "try.html", {
        **_ctx(request), "states": INDIAN_STATES, "max_chars": settings.trial_max_chars,
        "trial_enabled": settings.trial_enabled and not settings.demo_mode,
    })


@pages.get("/try/{token}")
def try_result_page(token: str, request: Request, db: Session = Depends(get_db)):
    run = db.scalar(select(TrialRun).where(TrialRun.token == token))
    if not run:
        raise HTTPException(status_code=404, detail="Trial not found. It may have expired.")
    if trial_service.expire_if_stale(run):
        db.commit()
    return templates.TemplateResponse(request, "try_result.html", {
        **_ctx(request), "run": run, "o": run.output or {}, "ver": run.verification or {}, "side": run.side,
    })


class TrialIn(BaseModel):
    narrative: str = Field(min_length=1, max_length=20000)
    side: str = "defence"
    state: str = Field(default="", max_length=80)
    offence_date: str = Field(default="", max_length=20)


@api.post("/trial", status_code=202)
def start_trial(body: TrialIn, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    ip = client_ip(request)
    trial_limiter.check(f"trial:{ip}")
    narrative = body.narrative.strip()
    if len(narrative) < 40:
        raise HTTPException(status_code=422, detail="Describe the case in a few sentences (at least 40 characters).")
    if len(narrative) > settings.trial_max_chars:
        raise HTTPException(status_code=422, detail=f"Keep the free trial under {settings.trial_max_chars} characters.")
    side = body.side if body.side in ("defence", "complainant") else "defence"
    state = body.state if body.state in INDIAN_STATES else ""
    offence_date = body.offence_date if re.fullmatch(r"\d{4}-\d{2}-\d{2}", body.offence_date or "") else ""
    try:
        run = trial_service.start_trial(db, ip, narrative, side, state, offence_date)
    except trial_service.TrialRefused as e:
        return JSONResponse({"detail": str(e), "sample_url": "/sample"}, status_code=e.status)
    if run.status == "pending":
        background.add_task(trial_service.run_trial_job, run.id)
    return {"token": run.token, "url": f"/try/{run.token}", "status": run.status}
