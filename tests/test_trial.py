"""Public sample page and the one-per-IP free trial."""
import os
import tempfile

if "DATABASE_URL" not in os.environ:
    _tmp = tempfile.mkdtemp()
    os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/trial.db"
    os.environ["UPLOAD_DIR"] = f"{_tmp}/uploads"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import TrialRun  # noqa: E402
from app.routers import trial as trial_router  # noqa: E402
from app.services import llm, trial as trial_service  # noqa: E402
from app.services.demo import DEMO_ANALYSIS  # noqa: E402
from app.services.sample_case import SAMPLE_INPUT, sample_analysis  # noqa: E402

S = get_settings()
H = {"X-Requested-With": "fetch"}
STORY = "My client lent Rs 2,00,000 to a neighbour in March 2026 by bank transfer; the cheque he gave bounced."


@pytest.fixture
def live(monkeypatch):
    """Pretend a real provider is configured; the model call returns a fixed analysis."""
    import json

    monkeypatch.setattr(S, "ai_provider", "gemini")
    monkeypatch.setattr(S, "gemini_api_key", "k")
    monkeypatch.setattr(S, "trial_enabled", True)
    monkeypatch.setattr(S, "trial_runs_per_ip", 1)
    monkeypatch.setattr(S, "trial_daily_limit", 30)
    calls = {"n": 0}

    def fake_run(**kw):
        calls["n"] += 1
        return llm.LLMResult(text=json.dumps(DEMO_ANALYSIS), model="gemini-3.8-flash", provider="gemini")

    monkeypatch.setattr(llm, "run", fake_run)
    db = SessionLocal()
    db.query(TrialRun).delete()
    db.commit()
    db.close()
    trial_router.trial_limiter.calls.clear()
    return calls


def _ip(monkeypatch, ip):
    monkeypatch.setattr(trial_router, "client_ip", lambda request: ip)


def test_sample_page_and_landing_teaser():
    with TestClient(app) as c:
        r = c.get("/sample")
        assert r.status_code == 200
        assert "SAMPLE ANALYSIS" in r.text and "Rangappa v. Sri Mohan" in r.text and "3 January 2027" in r.text
        home = c.get("/")
        assert "/sample" in home.text and "/try" in home.text and SAMPLE_INPUT["title"] in home.text
    out, ver = sample_analysis()
    assert ver["counts"]["no_source"] > 0 and ver["warnings"][0].startswith("SAMPLE ANALYSIS")


def test_trial_runs_once_per_ip(monkeypatch, live):
    _ip(monkeypatch, "203.0.113.5")
    with TestClient(app) as c:
        r = c.post("/api/trial", json={"narrative": STORY, "side": "complainant", "state": "Telangana"}, headers=H)
        assert r.status_code == 202, r.text
        page = c.get(r.json()["url"])  # background task has run inside TestClient
        assert page.status_code == 200 and "Two sides of" in page.text and "Hridaya Ranjan" in page.text
        again = c.post("/api/trial", json={"narrative": STORY}, headers=H)
        assert again.status_code == 429 and again.json()["sample_url"] == "/sample"
        _ip(monkeypatch, "198.51.100.7")  # a different network gets its own trial
        assert c.post("/api/trial", json={"narrative": STORY}, headers=H).status_code == 202
    assert live["n"] == 4  # two trials, each a research call and a drafting call
    db = SessionLocal()
    assert all("203.0.113.5" not in r.ip_hash for r in db.query(TrialRun).all())  # only hashes stored
    db.close()


def test_failed_trial_does_not_use_up_allowance(monkeypatch, live):
    _ip(monkeypatch, "203.0.113.9")

    def boom(**kw):
        raise llm.LLMError("Gemini's free-tier limit was reached", kind="limit")

    monkeypatch.setattr(llm, "run", boom)
    with TestClient(app) as c:
        r = c.post("/api/trial", json={"narrative": STORY}, headers=H)
        page = c.get(r.json()["url"])
        assert "could not be completed" in page.text and "free-tier limit" in page.text and "/sample" in page.text
        monkeypatch.setattr(llm, "run", lambda **kw: llm.LLMResult(text='{"case_snapshot": {"summary": "ok"}}',
                                                                  model="m", provider="gemini"))
        assert c.post("/api/trial", json={"narrative": STORY}, headers=H).status_code == 202


def test_daily_cap_and_validation(monkeypatch, live):
    monkeypatch.setattr(S, "trial_daily_limit", 1)
    with TestClient(app) as c:
        _ip(monkeypatch, "192.0.2.1")
        assert c.post("/api/trial", json={"narrative": "too short"}, headers=H).status_code == 422
        assert c.post("/api/trial", json={"narrative": STORY}).status_code == 403  # CSRF header required
        assert c.post("/api/trial", json={"narrative": STORY}, headers=H).status_code == 202
        _ip(monkeypatch, "192.0.2.2")
        r = c.post("/api/trial", json={"narrative": STORY}, headers=H)
        assert r.status_code == 429 and "Today's free trials" in r.json()["detail"]


def test_demo_mode_points_to_sample(monkeypatch):
    monkeypatch.setattr(S, "ai_provider", "auto")
    for k in ("gemini_api_key", "anthropic_api_key", "groq_api_key"):
        monkeypatch.setattr(S, k, "")
    with TestClient(app) as c:
        assert "not available right now" in c.get("/try").text
        r = c.post("/api/trial", json={"narrative": STORY}, headers=H)
        assert r.status_code == 503 and r.json()["sample_url"] == "/sample"


def test_unknown_trial_is_404():
    with TestClient(app) as c:
        assert c.get("/try/does-not-exist").status_code == 404


def test_ip_hash_is_salted():
    assert trial_service.ip_hash("1.2.3.4") != trial_service.ip_hash("1.2.3.5")
    assert len(trial_service.ip_hash("1.2.3.4")) == 64
