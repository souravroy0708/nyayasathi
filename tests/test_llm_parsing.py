"""Checks the Claude response handling (web search results, citations, pause_turn) with a mocked SDK."""
import json

import anthropic
from anthropic.types import Message

from app.services import llm
from app.services.verifier import verify


def _msg(content, stop="end_turn"):
    return Message.model_validate({
        "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-opus-5-5",
        "stop_reason": stop, "stop_sequence": None,
        "usage": {"input_tokens": 100, "output_tokens": 50},
        "content": content,
    })


def test_run_collects_sources_and_handles_pause(monkeypatch):
    analysis = {"applicable_law": [{"act": "BNS", "section": "318(4)", "sources": ["https://indiacode.nic.in/bns"]}], "precedents": []}
    first = _msg([
        {"type": "server_tool_use", "id": "srvtoolu_1", "name": "web_search", "input": {"query": "BNS 318"}},
        {"type": "web_search_tool_result", "tool_use_id": "srvtoolu_1", "content": [
            {"type": "web_search_result", "url": "https://indiacode.nic.in/bns", "title": "BNS", "encrypted_content": "x", "page_age": None}]},
    ], stop="pause_turn")
    second = _msg([{"type": "text", "text": "```json\n" + json.dumps(analysis) + "\n```"}])
    calls = []

    class FakeMessages:
        def create(self, **kw):
            calls.append(kw)
            return first if len(calls) == 1 else second

    class FakeClient:
        messages = FakeMessages()

    monkeypatch.setattr(llm, "_client", lambda: FakeClient())
    res = llm.run("sys", [{"role": "user", "content": "hi"}], "claude-opus-5-5", 1000)
    assert len(calls) == 2 and calls[1]["messages"][-1]["role"] == "assistant"  # pause_turn continued
    assert res.sources[0]["url"] == "https://indiacode.nic.in/bns"
    assert res.input_tokens == 200
    out = llm.parse_json_object(res.text)
    v = verify(out, res.sources)
    assert v["counts"]["verified"] == 1
    assert calls[0]["tools"][0]["type"] == "web_search_20250305"


def test_auth_error_maps_to_llm_error(monkeypatch):
    import httpx

    class FakeMessages:
        def create(self, **kw):
            req = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
            raise anthropic.AuthenticationError("bad key", response=httpx.Response(401, request=req), body=None)

    class FakeClient:
        messages = FakeMessages()

    monkeypatch.setattr(llm, "_client", lambda: FakeClient())
    try:
        llm.run("s", [{"role": "user", "content": "x"}], "m", 10)
    except llm.LLMError as e:
        assert "API key" in str(e)
    else:
        raise AssertionError("expected LLMError")


# ---- malformed model output must never crash the job, the verifier or the export --------------------------
MALFORMED = [
    {"applicable_law": ["BNS 318(4)", "BNS 316"]},
    {"opponent_view": "They will say it was cheating", "client_view": "Civil dispute"},
    {"applicable_law": [None, {"act": None, "section": 318, "sources": "https://indiankanoon.org/doc/1"}]},
    {"precedents": {"name": "X v Y"}, "strategy": ["Send notice"], "confidence": "low"},
    {"case_snapshot": "summary", "clarifying_questions": "How much?", "client_explainer": ["a", "b"]},
    [{"applicable_law": "BNS 318"}],
    "just text",
]


def test_malformed_output_is_normalized_and_verified():
    from app.services.normalize import normalize_output
    from app.services.verifier import verify

    for raw in MALFORMED:
        out = normalize_output(raw)
        assert isinstance(out, dict)
        verify(out, [], "2026-12-14")  # offence date set: runs the law-era check too
        for law in out.get("applicable_law", []):
            assert isinstance(law, dict) and isinstance(law["sources"], list)
        for key in ("opponent_view", "client_view", "strategy", "confidence", "case_snapshot"):
            assert key not in out or isinstance(out[key], dict)


def test_verifier_tolerates_raw_malformed_output():
    from app.services.verifier import verify

    for raw in MALFORMED:
        verify(raw if isinstance(raw, dict) else {}, [], "2026-12-14")


def test_export_handles_normalized_malformed_output():
    from datetime import datetime
    from types import SimpleNamespace

    from app.services.export import analysis_to_markdown
    from app.services.normalize import normalize_output
    from app.services.verifier import verify

    for raw in MALFORMED:
        out = normalize_output(raw)
        ver = verify(out, [], "2026-12-14")
        matter = SimpleNamespace(title="T", side="complainant", state="", court="", offence_date="2026-12-14",
                                 narrative="n", documents=[])
        analysis = SimpleNamespace(output=out, verification=ver, version=1, model="m", created_at=datetime(2026, 12, 14),
                                   is_demo=False, sources=[], duration_ms=0, prompt_version="x")
        md = analysis_to_markdown(matter, analysis)
        assert md.startswith("# Case brief")
