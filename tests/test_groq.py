"""Groq: provider selection, automatic fallback, request sizing for the free-tier token limit, and error mapping."""
import base64
import json

import httpx
import pytest
from google.genai import errors

from app.config import get_settings
from app.services import llm
from tests.test_gemini import FakeClient

S = get_settings()


@pytest.fixture
def keys(monkeypatch):
    monkeypatch.setattr(S, "ai_provider", "auto")
    monkeypatch.setattr(S, "anthropic_api_key", "")
    monkeypatch.setattr(S, "gemini_api_key", "g-key")
    monkeypatch.setattr(S, "groq_api_key", "groq-key")
    monkeypatch.setattr(S, "ai_fallback_enabled", True)
    monkeypatch.setattr(S, "groq_tokens_per_minute", 8000)
    return S


class FakeGroq:
    """Stands in for httpx.post; records request bodies."""

    def __init__(self, responses):
        self.responses, self.bodies = list(responses), []

    def __call__(self, url, json=None, headers=None, timeout=None):  # noqa: A002
        self.bodies.append(json)
        status, payload, hdrs = self.responses.pop(0)
        return httpx.Response(status, json=payload, headers=hdrs or {}, request=httpx.Request("POST", url))


def _ok(text):
    return 200, {"choices": [{"message": {"content": text}}], "usage": {"prompt_tokens": 900, "completion_tokens": 300}}, None


def test_selection_and_fallback_provider(monkeypatch, keys):
    assert S.provider == "gemini" and S.fallback_provider == "groq"
    monkeypatch.setattr(S, "ai_fallback_enabled", False)
    assert S.fallback_provider == "none"
    monkeypatch.setattr(S, "ai_fallback_enabled", True)
    monkeypatch.setattr(S, "gemini_api_key", "")
    assert S.provider == "groq" and S.fallback_provider == "none"  # Groq alone is the main provider
    assert S.model_for("analysis") == S.groq_model


def test_gemini_limit_falls_back_to_groq(monkeypatch, keys):
    fake_gemini = FakeClient([errors.APIError(429, {"error": {"message": "quota", "status": "RESOURCE_EXHAUSTED"}})])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake_gemini)
    groq = FakeGroq([_ok('{"ok": true}')])
    monkeypatch.setattr(httpx, "post", groq)

    r = llm.run("Return JSON.", [{"role": "user", "content": "hello"}], use_search=False)
    assert r.provider == "groq" and r.fallback_from == "gemini" and r.fallback_reason == "limit"
    assert json.loads(r.text) == {"ok": True}
    body = groq.bodies[0]
    assert body["model"] == S.groq_model and body["reasoning_effort"] == "low"
    assert "OUTPUT BUDGET" in body["messages"][0]["content"]


def test_non_limit_error_does_not_fall_back(monkeypatch, keys):
    bad_key = errors.APIError(400, {"error": {"message": "API key not valid", "status": "INVALID_ARGUMENT"}})
    monkeypatch.setattr(llm, "_gemini_client", lambda: FakeClient([bad_key]))
    groq = FakeGroq([_ok("unused")])
    monkeypatch.setattr(httpx, "post", groq)
    with pytest.raises(llm.LLMError, match="key"):
        llm.run("s", [{"role": "user", "content": "q"}], use_search=False)
    assert groq.bodies == []  # a bad key is the user's to fix, not a reason to switch providers


def test_both_providers_limited(monkeypatch, keys):
    monkeypatch.setattr(llm, "_gemini_client", lambda: FakeClient([errors.APIError(429, {"error": {"message": "q"}})]))
    monkeypatch.setattr(httpx, "post", FakeGroq([(429, {"error": {"message": "rate"}}, {"retry-after": "12"})]))
    with pytest.raises(llm.LLMError) as e:
        llm.run("s", [{"role": "user", "content": "q"}], use_search=False)
    assert e.value.kind == "limit" and "12 seconds" in str(e.value)


def test_request_fits_token_limit_and_reads_pdf_text(monkeypatch, keys):
    monkeypatch.setattr(S, "gemini_api_key", "")  # Groq as main provider
    groq = FakeGroq([_ok("{}")])
    monkeypatch.setattr(httpx, "post", groq)
    from app.services import documents
    monkeypatch.setattr(documents, "extract_text", lambda data, kind: "FIR text " * 4000)

    content = [
        {"type": "text", "text": "story " * 3000},
        {"type": "text", "text": "<<FIR.pdf>>"},
        {"type": "document", "source": {"type": "base64", "media_type": "application/pdf",
                                        "data": base64.b64encode(b"%PDF").decode()}},
        {"type": "text", "text": "<<photo.jpg>>"},
        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": "AAAA"}},
        {"type": "text", "text": "Return only the JSON object."},
    ]
    r = llm.run("SYSTEM " * 1000, [{"role": "user", "content": content}], max_tokens=16000)
    body = groq.bodies[0]
    chars = sum(len(m["content"]) for m in body["messages"])
    assert chars / llm.CHARS_PER_TOKEN + body["max_completion_tokens"] <= 8000
    assert body["max_completion_tokens"] >= 1200
    user = body["messages"][1]["content"]
    assert "trimmed" in user and user.rstrip().endswith("Return only the JSON object.")
    assert body["messages"][0]["content"].startswith("SYSTEM SYSTEM")  # system prompt kept intact
    assert r.skipped_files == ["photo.jpg"] and r.search_unavailable


def test_groq_errors(monkeypatch, keys):
    monkeypatch.setattr(S, "gemini_api_key", "")
    monkeypatch.setattr(httpx, "post", FakeGroq([(401, {"error": {"message": "bad"}}, None)]))
    with pytest.raises(llm.LLMError, match="GROQ_API_KEY"):
        llm.run("s", [{"role": "user", "content": "q"}])
    monkeypatch.setattr(httpx, "post", FakeGroq([(503, {"error": {"message": "down"}}, None)]))
    with pytest.raises(llm.LLMError) as e:
        llm.run("s", [{"role": "user", "content": "q"}])
    assert e.value.kind == "unavailable"


def test_fallback_warning_on_analysis(monkeypatch, keys, tmp_path):
    from types import SimpleNamespace

    from app.services import analysis as an
    from app.services.demo import DEMO_ANALYSIS

    result = llm.LLMResult(text=json.dumps(DEMO_ANALYSIS), model=S.groq_model, provider="groq",
                           search_unavailable=True, fallback_from="gemini", fallback_reason="limit",
                           skipped_files=["photo.jpg"])
    monkeypatch.setattr(llm, "run", lambda **kw: result)
    monkeypatch.setattr(an, "to_content_blocks", lambda docs: [])
    matter = SimpleNamespace(narrative="n", documents=[], offence_date=None, title="t", side="defence",
                             state="", court="", messages=[])
    monkeypatch.setattr(an, "matter_header", lambda m: "hdr")
    a = SimpleNamespace()
    an.execute(matter, a)
    w = a.verification["warnings"]
    assert w[0].startswith("BACKUP AI: Gemini hit its free-tier limit") and "photo.jpg" in w[1]


def test_network_failure_falls_back(monkeypatch, keys):
    class ProxyError(Exception):  # transports raise their own types, not httpx's
        pass

    monkeypatch.setattr(llm, "_gemini_client", lambda: FakeClient([ProxyError("403 Forbidden")]))
    monkeypatch.setattr(httpx, "post", FakeGroq([_ok("answer")]))
    r = llm.run("s", [{"role": "user", "content": "q"}], use_search=False)
    assert r.provider == "groq" and r.fallback_reason == "unavailable" and r.text == "answer"


def test_backup_gets_compact_senior_advocate_prompt(monkeypatch, keys):
    from app.services.prompts import ANALYSIS_SYSTEM, analysis_system_prompt

    monkeypatch.setattr(llm, "_gemini_client", lambda: FakeClient([errors.APIError(429, {"error": {"message": "q"}})]))
    groq = FakeGroq([_ok("{}")])
    monkeypatch.setattr(httpx, "post", groq)
    llm.run(analysis_system_prompt(), [{"role": "user", "content": "facts"}], use_search=False,
            system_compact=analysis_system_prompt(compact=True))
    sent = groq.bodies[0]["messages"][0]["content"]
    assert "Senior Advocate" in sent and "no web search" in sent and "trimmed" not in sent
    assert len(sent) < len(ANALYSIS_SYSTEM)
    assert "Senior Advocate" in ANALYSIS_SYSTEM and "BNSS 528" in ANALYSIS_SYSTEM and "Order XXXVII" in ANALYSIS_SYSTEM
