"""Background analysis jobs: stale-job expiry, failure reporting, inline mode and SQLite column migration."""
import os
import sqlite3
import tempfile
from datetime import datetime, timedelta, timezone

_tmp = tempfile.mkdtemp()
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_tmp}/jobs.db")
os.environ.setdefault("UPLOAD_DIR", f"{_tmp}/uploads")
os.environ["ANTHROPIC_API_KEY"] = ""

from fastapi.testclient import TestClient  # noqa: E402

from app import database  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Analysis  # noqa: E402
from app.services import analysis as svc  # noqa: E402
from app.services import llm  # noqa: E402

H = {"X-Requested-With": "fetch"}


def _setup(c, email):
    c.post("/api/auth/register", json={"name": "Adv Jobs", "email": email, "password": "supersecret1"}, headers=H)
    return c.post("/api/matters", json={"title": "Jobs", "narrative": "Some facts."}, headers=H).json()["id"]


def test_failed_job_reports_error(monkeypatch):
    def boom(matter, analysis):
        raise llm.LLMError("The AI provider is rate-limiting requests. Try again in a minute.")

    monkeypatch.setattr(svc, "execute", boom)
    with TestClient(app) as c:
        mid = _setup(c, "fail@example.in")
        job = c.post(f"/api/matters/{mid}/analyses", headers=H).json()
        res = c.get(f"/api/analyses/{job['id']}").json()
        assert res["status"] == "failed" and "rate-limiting" in res["error"]
        m = c.get(f"/api/matters/{mid}").json()
        assert m["latest_analysis"] is None and m["active_job"] is None


def test_stale_job_expires_and_new_one_starts(monkeypatch):
    with TestClient(app) as c:
        mid = _setup(c, "stale@example.in")
        db = database.SessionLocal()
        old = Analysis(matter_id=mid, version=1, status="running", output={}, sources=[], verification={},
                       created_at=datetime.now(timezone.utc) - timedelta(hours=1))
        db.add(old)
        db.commit()
        old_id = old.id
        db.close()
        r = c.post(f"/api/matters/{mid}/analyses", headers=H)
        assert r.status_code == 202 and r.json()["id"] != old_id
        assert c.get(f"/api/analyses/{old_id}").json()["status"] == "failed"


def test_inline_mode(monkeypatch):
    monkeypatch.setattr(get_settings(), "analysis_background", False)
    with TestClient(app) as c:
        mid = _setup(c, "inline@example.in")
        r = c.post(f"/api/matters/{mid}/analyses", headers=H)
        assert r.status_code == 201 and r.json()["status"] == "done"


def test_migration_adds_columns():
    path = os.path.join(_tmp, "old.db")
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE analyses (id INTEGER PRIMARY KEY, matter_id INTEGER, version INTEGER)")
    con.commit()
    con.close()
    from sqlalchemy import create_engine

    old_engine, old_url = database.engine, database.settings.database_url
    database.engine = create_engine(f"sqlite:///{path}")
    try:
        database._add_missing_columns()
    finally:
        database.engine = old_engine
    cols = {row[1] for row in sqlite3.connect(path).execute("PRAGMA table_info(analyses)")}
    assert {"status", "error"} <= cols
    assert database.settings.database_url == old_url
