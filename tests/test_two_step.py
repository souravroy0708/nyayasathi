"""Gemini two-step analysis: research with search (plain text), then JSON with no tools, full context each time."""
import json
from types import SimpleNamespace

import pytest
from google.genai import errors

from app.config import get_settings
from app.services import analysis as an, llm
from app.services.demo import DEMO_ANALYSIS
from tests.test_gemini import FakeClient, _resp

S = get_settings()


@pytest.fixture(autouse=True)
def gemini(monkeypatch):
    monkeypatch.setattr(S, "ai_provider", "gemini")
    monkeypatch.setattr(S, "gemini_api_key", "k")
    monkeypatch.setattr(S, "groq_api_key", "")
    monkeypatch.setattr(S, "web_search_enabled", True)
    monkeypatch.setattr(S, "analysis_two_step", True)
    monkeypatch.setattr(llm, "_gemini_working", {})


def _matter():
    return SimpleNamespace(title="T", narrative="Client lent Rs 2,00,000; the cheque bounced.", documents=[],
                           side="complainant", state="Telangana", court_level="", offence_date="2026-12-03",
                           messages=[])


def test_research_then_draft(monkeypatch):
    memo = _resp("1. FACTS ... NI Act s.138 https://indiankanoon.org/doc/1/",
                 chunks=[{"uri": "https://vertexaisearch.cloud.google.com/r/1", "title": "indiankanoon.org",
                          "domain": "indiankanoon.org"}])
    fake = FakeClient([memo, _resp(json.dumps(DEMO_ANALYSIS))])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    a = SimpleNamespace()
    an.execute(_matter(), a)

    step1, step2 = fake.models.calls
    assert step1["config"].tools and "RESEARCH ONLY" in step1["config"].system_instruction
    assert step2["config"].tools is None and step2["config"].response_mime_type == "application/json"
    assert "WORKING FROM THE RESEARCH MEMO" in step2["config"].system_instruction
    sent2 = json.dumps([str(c) for c in step2["contents"]])
    assert "Client lent Rs 2,00,000" in sent2 and "NI Act s.138" in sent2 and "vertexaisearch" in sent2  # full context
    assert a.sources and a.sources[0]["domain"] == "indiankanoon.org"  # checked against step-1 retrievals
    assert a.output["case_snapshot"]


def test_research_failure_still_drafts(monkeypatch):
    bad = errors.APIError(429, {"error": {"message": "Resource exhausted. Please try again later."}})
    # step 1: search refused, retried without search, fails again; step 2 drafts without research
    fake = FakeClient([bad, bad, _resp(json.dumps(DEMO_ANALYSIS))])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    a = SimpleNamespace()
    an.execute(_matter(), a)
    last = fake.models.calls[-1]
    assert last["config"].tools is None and "Research was unavailable" in json.dumps([str(c) for c in last["contents"]])
    assert any("research was not available" in w.lower() for w in a.verification["warnings"])


def test_single_call_when_two_step_off(monkeypatch):
    monkeypatch.setattr(S, "analysis_two_step", False)
    fake = FakeClient([_resp(json.dumps(DEMO_ANALYSIS))])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    an.execute(_matter(), SimpleNamespace())
    assert len(fake.models.calls) == 1
