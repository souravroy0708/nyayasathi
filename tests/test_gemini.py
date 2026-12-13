"""Gemini provider: selection, response parsing, search fallback, attachments, and site-level citation matching."""
import base64

import pytest
from google.genai import errors, types

from app.config import get_settings
from app.services import llm
from app.services.verifier import verify

S = get_settings()


@pytest.fixture
def gemini(monkeypatch):
    monkeypatch.setattr(S, "ai_provider", "auto")
    monkeypatch.setattr(S, "anthropic_api_key", "")
    monkeypatch.setattr(S, "gemini_api_key", "test-key")
    return S


def _resp(text: str, chunks=()):
    return types.GenerateContentResponse.model_validate({
        "candidates": [{
            "content": {"role": "model", "parts": [{"text": text}]},
            "finish_reason": "STOP",
            "grounding_metadata": {"grounding_chunks": [{"web": c} for c in chunks]},
        }],
        "usage_metadata": {"prompt_token_count": 120, "candidates_token_count": 40},
    })


class FakeModels:
    def __init__(self, responses):
        self.responses, self.calls = list(responses), []

    def generate_content(self, model, contents, config):
        self.calls.append({"model": model, "contents": contents, "config": config})
        r = self.responses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


class FakeClient:
    def __init__(self, responses):
        self.models = FakeModels(responses)


def test_provider_selection(monkeypatch):
    monkeypatch.setattr(S, "ai_provider", "auto")
    monkeypatch.setattr(S, "anthropic_api_key", "")
    monkeypatch.setattr(S, "gemini_api_key", "")
    assert S.provider == "none" and S.demo_mode
    monkeypatch.setattr(S, "gemini_api_key", "g")
    assert S.provider == "gemini" and S.model_for("analysis") == S.gemini_model
    monkeypatch.setattr(S, "anthropic_api_key", "a")
    assert S.provider == "anthropic"  # auto prefers Anthropic when both keys exist
    monkeypatch.setattr(S, "ai_provider", "gemini")
    assert S.provider == "gemini"
    monkeypatch.setattr(S, "gemini_api_key", "")
    assert S.provider == "none"  # forced provider without its key -> demo


def test_gemini_parses_text_sources_and_site_match(gemini, monkeypatch):
    chunks = [{"uri": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/abc", "title": "indiacode.nic.in",
               "domain": "indiacode.nic.in"}]
    fake = FakeClient([_resp('{"applicable_law": [{"act": "BNS", "section": "318(4)", '
                             '"sources": ["https://www.indiacode.nic.in/handle/123"]}], "precedents": []}', chunks)])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    res = llm.run("sys", [{"role": "user", "content": "hi"}], max_tokens=1000)
    assert res.provider == "gemini" and res.input_tokens == 120 and not res.search_unavailable
    assert fake.models.calls[0]["config"].tools  # Google Search grounding requested
    assert fake.models.calls[0]["model"] == S.gemini_model
    out = llm.parse_json_object(res.text)
    v = verify(out, res.sources)
    assert out["applicable_law"][0]["_check"]["status"] == "site_match"
    assert v["counts"]["site_match"] == 1


def test_gemini_retries_without_search_when_quota_refused(gemini, monkeypatch):
    refused = errors.ClientError(429, {"error": {"code": 429, "message": "Search grounding quota exceeded", "status": "RESOURCE_EXHAUSTED"}})
    fake = FakeClient([refused, _resp("plain answer")])
    monkeypatch.setattr(llm, "_gemini_client", lambda: fake)
    res = llm.run("sys", [{"role": "user", "content": "hi"}], max_tokens=1000, purpose="chat")
    assert res.text == "plain answer" and res.search_unavailable
    assert fake.models.calls[1]["config"].tools is None


def test_gemini_rate_limit_without_search_is_reported(gemini, monkeypatch):
    limited = errors.ClientError(429, {"error": {"code": 429, "message": "Quota exceeded", "status": "RESOURCE_EXHAUSTED"}})
    monkeypatch.setattr(llm, "_gemini_client", lambda: FakeClient([limited]))
    with pytest.raises(llm.LLMError, match="free-tier limit"):
        llm.run("sys", [{"role": "user", "content": "hi"}], max_tokens=100, use_search=False)


def test_gemini_bad_key_message(gemini, monkeypatch):
    bad = errors.ClientError(400, {"error": {"code": 400, "message": "API key not valid. Please pass a valid API key.", "status": "INVALID_ARGUMENT"}})
    monkeypatch.setattr(llm, "_gemini_client", lambda: FakeClient([bad]))
    with pytest.raises(llm.LLMError, match="Gemini API key is invalid"):
        llm.run("sys", [{"role": "user", "content": "hi"}], max_tokens=100)


def test_attachments_and_roles_convert(gemini):
    png = base64.b64encode(b"\x89PNG fake").decode()
    msgs = [
        {"role": "user", "content": [{"type": "text", "text": "FIR attached"},
                                     {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": png}}]},
        {"role": "assistant", "content": "Noted."},
        {"role": "user", "content": "What next?"},
    ]
    contents = llm._to_gemini_contents(msgs)
    assert [c.role for c in contents] == ["user", "model", "user"]
    assert contents[0].parts[1].inline_data.mime_type == "image/png"


def test_full_analysis_job_with_gemini(gemini, monkeypatch):
    import json

    from fastapi.testclient import TestClient

    from app.main import app
    from app.services.demo import DEMO_ANALYSIS

    out = json.loads(json.dumps(DEMO_ANALYSIS))
    out["applicable_law"][0]["sources"] = ["https://indiankanoon.org/doc/1/"]
    chunks = [{"uri": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/x", "title": "indiankanoon.org", "domain": "indiankanoon.org"}]
    monkeypatch.setattr(llm, "_gemini_client", lambda: FakeClient([_resp("```json\n" + json.dumps(out) + "\n```", chunks)]))
    H = {"X-Requested-With": "fetch"}
    with TestClient(app) as c:
        c.post("/api/auth/register", json={"name": "Adv G", "email": "gem@example.in", "password": "supersecret1"}, headers=H)
        mid = c.post("/api/matters", json={"title": "G", "narrative": "facts"}, headers=H).json()["id"]
        job = c.post(f"/api/matters/{mid}/analyses", headers=H).json()
        a = c.get(f"/api/analyses/{job['id']}").json()
        assert a["status"] == "done" and a["model"] == S.gemini_model and not a["is_demo"]
        assert a["verification"]["counts"]["site_match"] == 1
        assert any("redirect links" in w for w in a["verification"]["warnings"])
        assert c.get("/healthz").json()["provider"] == "gemini"
