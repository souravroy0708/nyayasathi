"""LLM clients behind one `run()` function: Anthropic Claude (web search tool) or Google Gemini (Google Search grounding).

Callers pass Anthropic-style messages (text, image and document blocks); each provider adapter converts them.
"""
import base64
import json
import logging
import re
import time
from dataclasses import dataclass, field

from ..config import get_settings

log = logging.getLogger("nyayasathi.llm")
settings = get_settings()


class LLMError(RuntimeError):
    pass


@dataclass
class LLMResult:
    text: str
    # Pages retrieved by live search: [{"url", "title", "domain"?}]. Gemini URLs are Google redirect links.
    sources: list[dict] = field(default_factory=list)
    cited: list[dict] = field(default_factory=list)  # [{"url", "title", "cited_text"}] citations on text (Claude)
    model: str = ""
    provider: str = ""
    search_unavailable: bool = False  # search was requested but the provider/plan refused it
    input_tokens: int = 0
    output_tokens: int = 0
    duration_ms: int = 0


def run(system: str, messages: list[dict], model: str | None = None, max_tokens: int = 4000,
        use_search: bool = True, purpose: str = "analysis") -> LLMResult:
    """Call the active provider. `model=None` picks the configured model for `purpose` (analysis | chat)."""
    model = model or settings.model_for(purpose)
    if settings.provider == "gemini":
        return _run_gemini(system, messages, model, max_tokens, use_search)
    return _run_anthropic(system, messages, model, max_tokens, use_search)


# ------------------------------------------------------------------------------------------ Anthropic (Claude)
def _client():
    import anthropic

    return anthropic.Anthropic(api_key=settings.anthropic_api_key, timeout=600, max_retries=2)


def _web_search_tool() -> dict:
    tool = {"type": "web_search_20250305", "name": "web_search", "max_uses": settings.web_search_max_uses,
            "user_location": {"type": "approximate", "country": "IN", "timezone": "Asia/Kolkata"}}
    if settings.allowed_domains:
        tool["allowed_domains"] = settings.allowed_domains
    return tool


def _run_anthropic(system: str, messages: list[dict], model: str, max_tokens: int, use_search: bool) -> LLMResult:
    """Call Claude, continuing through `pause_turn` (long server-side tool runs)."""
    import anthropic

    client = _client()
    tools = [_web_search_tool()] if (use_search and settings.web_search_enabled) else []
    convo = list(messages)
    started = time.monotonic()
    texts: list[str] = []
    sources: dict[str, dict] = {}
    cited: dict[str, dict] = {}
    in_tok = out_tok = 0

    for _ in range(5):
        try:
            kwargs = dict(model=model, max_tokens=max_tokens, system=system, messages=convo)
            if tools:
                kwargs["tools"] = tools
            resp = client.messages.create(**kwargs)
        except anthropic.AuthenticationError as e:
            raise LLMError("The Anthropic API key is invalid. Check ANTHROPIC_API_KEY.") from e
        except anthropic.RateLimitError as e:
            raise LLMError("The AI provider is rate-limiting requests. Try again in a minute.") from e
        except anthropic.BadRequestError as e:
            raise LLMError(f"The AI provider rejected the request: {getattr(e, 'message', e)}") from e
        except anthropic.APIError as e:
            raise LLMError(f"AI provider error: {getattr(e, 'message', e)}") from e

        in_tok += resp.usage.input_tokens
        out_tok += resp.usage.output_tokens

        for block in resp.content:
            btype = getattr(block, "type", "")
            if btype == "text":
                texts.append(block.text)
                for c in getattr(block, "citations", None) or []:
                    url = getattr(c, "url", None)
                    if url:
                        cited[url] = {"url": url, "title": getattr(c, "title", "") or url,
                                      "cited_text": getattr(c, "cited_text", "")}
            elif btype == "web_search_tool_result":
                content = getattr(block, "content", None)
                if isinstance(content, list):
                    for r in content:
                        url = getattr(r, "url", None)
                        if url:
                            sources[url] = {"url": url, "title": getattr(r, "title", "") or url,
                                            "page_age": getattr(r, "page_age", None)}

        if resp.stop_reason == "pause_turn":
            # Server tool loop hit its iteration limit: send the assistant turn back unchanged to continue.
            convo = convo + [{"role": "assistant", "content": resp.content}]
            continue
        if resp.stop_reason == "max_tokens":
            log.warning("Response hit max_tokens (%s)", max_tokens)
        break

    return LLMResult(
        text="".join(texts).strip(), sources=list(sources.values()), cited=list(cited.values()),
        model=model, provider="anthropic", input_tokens=in_tok, output_tokens=out_tok,
        duration_ms=int((time.monotonic() - started) * 1000),
    )


# ------------------------------------------------------------------------------------------ Google Gemini
GEMINI_MAX_INLINE_BYTES = 14_000_000  # inline request limit is ~20 MB after base64 encoding


def _gemini_client():
    from google import genai
    from google.genai import types

    return genai.Client(api_key=settings.gemini_api_key, http_options=types.HttpOptions(timeout=600_000))


def _to_gemini_contents(messages: list[dict]) -> list:
    """Convert Anthropic-style messages into Gemini Content objects."""
    from google.genai import types

    contents, budget = [], GEMINI_MAX_INLINE_BYTES
    for m in messages:
        role = "model" if m["role"] == "assistant" else "user"
        blocks = m["content"] if isinstance(m["content"], list) else [{"type": "text", "text": str(m["content"])}]
        parts = []
        for b in blocks:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "text":
                parts.append(types.Part(text=b["text"]))
            elif b.get("type") in ("image", "document") and b.get("source", {}).get("type") == "base64":
                data = base64.b64decode(b["source"]["data"])
                if len(data) <= budget:
                    budget -= len(data)
                    parts.append(types.Part.from_bytes(data=data, mime_type=b["source"]["media_type"]))
                else:
                    parts.append(types.Part(text="<<attachment skipped: total upload size too large for Gemini>>"))
        if parts:
            contents.append(types.Content(role=role, parts=parts))
    return contents


def _gemini_error(e) -> LLMError:
    code = getattr(e, "code", None)
    msg = getattr(e, "message", None) or str(e)
    if code in (400, 403) and ("API key" in msg or "API_KEY" in msg or "permission" in msg.lower()):
        return LLMError("The Gemini API key is invalid or not allowed. Check GEMINI_API_KEY.")
    if code == 429:
        return LLMError("Gemini's free-tier limit was reached (requests per minute or per day). "
                        "Wait a minute, or try again tomorrow if the daily limit is used up.")
    if code == 404:
        return LLMError(f"Gemini model not found. Check GEMINI_MODEL (currently '{settings.gemini_model}').")
    return LLMError(f"Gemini error: {msg}")


def _run_gemini(system: str, messages: list[dict], model: str, max_tokens: int, use_search: bool) -> LLMResult:
    from google.genai import errors, types

    client = _gemini_client()
    contents = _to_gemini_contents(messages)
    search = use_search and settings.web_search_enabled
    started = time.monotonic()
    search_unavailable = False

    def call(with_search: bool):
        config = types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=max(max_tokens, 8000),
            tools=[types.Tool(google_search=types.GoogleSearch())] if with_search else None,
        )
        return client.models.generate_content(model=model, contents=contents, config=config)

    try:
        resp = call(search)
    except errors.APIError as e:
        # Free-tier projects may have little or no Google Search grounding quota: retry once without search.
        if search and getattr(e, "code", None) in (400, 429) and "key" not in (getattr(e, "message", "") or "").lower():
            log.warning("Gemini search grounding refused (%s); retrying without search", getattr(e, "code", None))
            search_unavailable = True
            try:
                resp = call(False)
            except errors.APIError as e2:
                raise _gemini_error(e2) from e2
        else:
            raise _gemini_error(e) from e

    try:
        text = resp.text or ""
    except Exception:  # noqa: BLE001  (blocked or empty candidates)
        text = ""
    if not text:
        reason = ""
        try:
            reason = str(resp.candidates[0].finish_reason)
        except Exception:  # noqa: BLE001
            pass
        raise LLMError(f"Gemini returned no text{f' ({reason})' if reason else ''}. Please try again.")

    sources: dict[str, dict] = {}
    try:
        meta = resp.candidates[0].grounding_metadata
        for chunk in (getattr(meta, "grounding_chunks", None) or []):
            web = getattr(chunk, "web", None)
            if web and getattr(web, "uri", None):
                domain = (getattr(web, "domain", None) or getattr(web, "title", None) or "").strip().lower()
                sources[web.uri] = {"url": web.uri, "title": getattr(web, "title", None) or domain or web.uri,
                                    "domain": domain}
    except (IndexError, AttributeError, TypeError):
        pass

    usage = getattr(resp, "usage_metadata", None)
    return LLMResult(
        text=text.strip(), sources=list(sources.values()), cited=[], model=model, provider="gemini",
        search_unavailable=search_unavailable,
        input_tokens=getattr(usage, "prompt_token_count", 0) or 0,
        output_tokens=getattr(usage, "candidates_token_count", 0) or 0,
        duration_ms=int((time.monotonic() - started) * 1000),
    )


# ------------------------------------------------------------------------------------------ JSON helpers
_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def parse_json_object(text: str) -> dict:
    """Extract the JSON object from model text (tolerates fences or stray prose)."""
    cleaned = _FENCE.sub("", text.strip())
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("No JSON object found in model output.")
    return json.loads(cleaned[start:end + 1])


def repair_json(broken: str) -> dict:
    """One cheap retry: ask the chat model to return the same content as valid JSON."""
    result = run(
        system="You convert text into one valid JSON object. Output only the JSON object, nothing else.",
        messages=[{"role": "user", "content": f"Fix this into valid JSON, keeping all content:\n\n{broken[:60000]}"}],
        max_tokens=settings.analysis_max_tokens,
        use_search=False,
        purpose="chat",
    )
    return parse_json_object(result.text)
