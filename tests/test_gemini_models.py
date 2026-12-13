"""Gemini model names change: a retired or paid-only model must not break analyses."""
from types import SimpleNamespace

import pytest
from google.genai import errors

from app.config import get_settings
from app.services import llm
from tests.test_gemini import FakeClient, _resp

S = get_settings()


@pytest.fixture(autouse=True)
def gemini(monkeypatch):
    monkeypatch.setattr(S, "ai_provider", "gemini")
    monkeypatch.setattr(S, "gemini_api_key", "k")
    monkeypatch.setattr(S, "groq_api_key", "")
    monkeypatch.setattr(llm, "_gemini_working", {})
    monkeypatch.setattr(llm, "_gemini_discovered", None)


def _404():
    return errors.APIError(404, {"error": {"message": "models/gemini-flash-latest is not found", "status": "NOT_FOUND"}})


def test_retired_model_switches_and_is_remembered(monkeypatch):
    fake = FakeClient([_404(), _resp("ok")])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    r = llm.run("s", [{"role": "user", "content": "q"}], model="gemini-flash-latest", use_search=False)
    assert r.text == "ok" and r.model == llm.GEMINI_FALLBACK_MODELS[0]
    assert [c["model"] for c in fake.models.calls] == ["gemini-flash-latest", llm.GEMINI_FALLBACK_MODELS[0]]

    fake2 = FakeClient([_resp("again")])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake2)
    llm.run("s", [{"role": "user", "content": "q"}], model="gemini-flash-latest", use_search=False)
    assert fake2.models.calls[0]["model"] == llm.GEMINI_FALLBACK_MODELS[0]  # no wasted call on the dead name


def test_zero_quota_model_is_skipped(monkeypatch):
    zero = errors.APIError(429, {"error": {"message": "Quota exceeded for metric generate_content_free_tier_requests, limit: 0"}})
    fake = FakeClient([zero, _resp("lite ok")])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    r = llm.run("s", [{"role": "user", "content": "q"}], model="gemini-3.8-flash", use_search=False)
    assert r.text == "lite ok" and r.model == llm.GEMINI_FALLBACK_MODELS[1]


def test_ordinary_rate_limit_is_not_a_model_problem(monkeypatch):
    busy = errors.APIError(429, {"error": {"message": "Resource exhausted. Please try again later."}})
    monkeypatch.setattr(llm, "_gemini_client", lambda: FakeClient([busy]))
    with pytest.raises(llm.LLMError) as e:
        llm.run("s", [{"role": "user", "content": "q"}], model="gemini-3.8-flash", use_search=False)
    assert e.value.kind == "limit"


def test_discovery_when_every_known_name_fails(monkeypatch):
    n = 1 + len(llm.GEMINI_FALLBACK_MODELS)  # configured name, then each known fallback
    fake = FakeClient([_404() for _ in range(n)] + [_resp("found")])
    fake.models.list = lambda: [SimpleNamespace(name="models/gemini-9-flash", supported_actions=["generateContent"]),
                                SimpleNamespace(name="models/gemini-9-flash-image", supported_actions=["generateContent"]),
                                SimpleNamespace(name="models/text-embedding-9", supported_actions=["embedContent"])]
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    r = llm.run("s", [{"role": "user", "content": "q"}], model="old-name", use_search=False)
    assert r.text == "found" and r.model == "gemini-9-flash"


def test_nothing_works_gives_clear_error(monkeypatch):
    fake = FakeClient([_404() for _ in range(20)])
    fake.models.list = lambda: []
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    with pytest.raises(llm.LLMError, match="No Gemini model worked"):
        llm.run("s", [{"role": "user", "content": "q"}], model="old-name", use_search=False)
