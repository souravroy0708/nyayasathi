"""No-account trial: one live analysis per visitor IP (text only), run as a background job like normal analyses."""
import hashlib
import logging
import secrets
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import SessionLocal
from ..models import TrialRun
from . import llm
from .analysis import execute

log = logging.getLogger("nyayasathi.trial")
settings = get_settings()


class TrialRefused(Exception):
    def __init__(self, message: str, status: int = 429):
        super().__init__(message)
        self.status = status


def ip_hash(ip: str) -> str:
    return hashlib.sha256(f"{settings.secret_key}|trial|{ip}".encode()).hexdigest()


def _today_start() -> datetime:
    now = datetime.now(timezone.utc)
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def purge_old(db: Session) -> None:
    cutoff = datetime.now(timezone.utc) - timedelta(days=settings.trial_retention_days)
    for run in db.scalars(select(TrialRun).where(TrialRun.created_at < cutoff)):
        db.delete(run)


def start_trial(db: Session, ip: str, narrative: str, side: str, state: str, offence_date: str) -> TrialRun:
    """Create a trial job, or return the visitor's job that is still running. Raises TrialRefused."""
    if not settings.trial_enabled:
        raise TrialRefused("The free trial is switched off. Read the sample analysis, or create a free account.", 403)
    if settings.demo_mode:
        raise TrialRefused("Live analysis is not available right now. Read the sample analysis instead.", 503)
    purge_old(db)
    h = ip_hash(ip)
    active = db.scalar(select(TrialRun).where(TrialRun.ip_hash == h, TrialRun.status.in_(("pending", "running"))))
    if active:
        return active
    used = db.scalar(select(func.count()).select_from(TrialRun).where(TrialRun.ip_hash == h,
                                                                      TrialRun.status == "done")) or 0
    if used >= settings.trial_runs_per_ip:
        raise TrialRefused("You have already used your free trial from this network. Create a free account to "
                           "analyse more matters, or read the sample analysis.")
    today = db.scalar(select(func.count()).select_from(TrialRun).where(TrialRun.created_at >= _today_start(),
                                                                       TrialRun.status != "failed")) or 0
    if today >= settings.trial_daily_limit:
        raise TrialRefused("Today's free trials are used up. Read the sample analysis, try again tomorrow, or "
                           "create a free account.")
    run = TrialRun(token=secrets.token_urlsafe(24), ip_hash=h, side=side, state=state, offence_date=offence_date,
                   narrative=narrative)
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


def run_trial_job(run_id: int) -> None:
    """Background entry point: own DB session, never raises."""
    db = SessionLocal()
    started = time.monotonic()
    try:
        run = db.get(TrialRun, run_id)
        if not run or run.status not in ("pending", "running"):
            return
        run.status = "running"
        db.commit()
        matter = SimpleNamespace(title="Free trial matter", narrative=run.narrative, documents=[], side=run.side,
                                 state=run.state, court_level="", offence_date=run.offence_date, messages=[])
        result = SimpleNamespace()
        try:
            execute(matter, result)
            if getattr(result, "is_demo", False):
                raise llm.LLMError("Live analysis is not available right now.")
            run.output, run.verification = result.output, result.verification
            run.sources, run.model = result.sources, result.model
            run.status = "done"
        except llm.LLMError as e:
            run.status, run.error = "failed", str(e)
        except Exception as e:  # noqa: BLE001
            log.exception("Trial job %s crashed", run_id)
            run.status = "failed"
            run.error = f"Something went wrong while analysing ({type(e).__name__}, trial {run_id})."
        run.duration_ms = int((time.monotonic() - started) * 1000)
        db.commit()
    finally:
        db.close()


def expire_if_stale(run: TrialRun) -> bool:
    if run.status not in ("pending", "running"):
        return False
    created = run.created_at if run.created_at.tzinfo else run.created_at.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) - created > timedelta(minutes=settings.analysis_stale_minutes):
        run.status, run.error = "failed", "The analysis was interrupted. Please try again."
        return True
    return False
