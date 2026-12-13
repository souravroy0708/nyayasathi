"""LLM clients behind one `run()` function: Anthropic Claude (web search tool), Google Gemini (Google Search
grounding) or Groq (text only, no search). With a Groq key set beside another provider, Groq is the automatic
fallback when that provider is rate-limited or unavailable.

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
    """`kind` is "limit" (rate or quota limit), "unavailable" (overloaded, outage, network) or "error"."""

    def __init__(self, message: str, kind: str = "error"):
        super().__init__(message)
        self.kind = kind


@dataclass
class LLMResult:
    text: str
    # Pages retrieved by live search: [{"url", "title", "domain"?}]. Gemini URLs are Google redirect links.
    sources: list[dict] = field(default_factory=list)
    cited: list[dict] = field(default_factory=list)  # [{"url", "title", "cited_text"}] citations on text (Claude)
    model: str = ""
    provider: str = ""
    search_unavailable: bool = False  # search was requested but the provider/plan refused it
    fallback_from: str = ""  # main provider that failed when this result came from the fallback
    fallback_reason: str = ""  # "limit" or "unavailable"
    skipped_files: list[str] = field(default_factory=list)  # attachments the model could not read (images on Groq)
    input_tokens: int = 0
    output_tokens: int = 0
    duration_ms: int = 0


def run(system: str, messages: list[dict], model: str | None = None, max_tokens: int = 4000,
        use_search: bool = True, purpose: str = "analysis", system_compact: str | None = None,
        json_mode: bool = False, allow_fallback: bool = True) -> LLMResult:
    """Call the active provider. `model=None` picks the configured model for `purpose` (analysis | chat)."""
    primary = settings.provider
    try:
        return _run_provider(primary, system, messages, model or settings.model_for(purpose), max_tokens, use_search,
                             system_compact, json_mode)
    except LLMError as e:
        backup = settings.fallback_provider
        if not allow_fallback or backup == "none" or e.kind not in ("limit", "unavailable"):
            raise
        log.warning("%s failed (%s: %s); falling back to %s", primary, e.kind, e, backup)
        try:
            result = _run_provider(backup, system, messages, settings.model_for_provider(backup, purpose),
                                   max_tokens, use_search, system_compact, json_mode)
        except LLMError as e2:
            raise LLMError(f"{e} The backup AI ({backup}) also failed: {e2}", kind=e2.kind) from e2
        result.fallback_from, result.fallback_reason = primary, e.kind
        return result


def _run_provider(provider: str, system: str, messages: list[dict], model: str, max_tokens: int,
                  use_search: bool, system_compact: str | None = None, json_mode: bool = False) -> LLMResult:
    if provider == "gemini":
        return _run_gemini(system, messages, model, max_tokens, use_search, json_mode)
    if provider == "groq":  # small token budget: use the short prompt when the caller has one
        return _run_groq(system_compact or system, messages, model, max_tokens, use_search)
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
            raise LLMError("The AI provider is rate-limiting requests. Try again in a minute.", kind="limit") from e
        except (anthropic.APIConnectionError, anthropic.InternalServerError) as e:
            raise LLMError(f"The AI provider is unavailable right now: {getattr(e, 'message', e)}",
                           kind="unavailable") from e
        except anthropic.BadRequestError as e:
            raise LLMError(f"The AI provider rejected the request: {getattr(e, 'message', e)}") from e
        except anthropic.APIError as e:
            status = getattr(e, "status_code", None) or 0
            raise LLMError(f"AI provider error: {getattr(e, 'message', e)}",
                           kind="unavailable" if status >= 500 else "error") from e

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
                        "Wait a minute, or try again tomorrow if the daily limit is used up.", kind="limit")
    if isinstance(code, int) and code >= 500:
        return LLMError(f"Gemini is unavailable right now ({code}). Please try again shortly.", kind="unavailable")
    if code == 404:
        return LLMError(f"Gemini model not found. Check GEMINI_MODEL (currently '{settings.gemini_model}').")
    return LLMError(f"Gemini error: {msg}")


class _ModelUnavailable(Exception):
    """This Gemini model name is unknown, retired or not on the key's plan: try the next candidate."""


# Preference order when the configured model is unavailable. Google retires names and aliases over time.
GEMINI_FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite",
                          "gemini-3.1-flash-lite", "gemini-2.5-flash", "gemini-2.5-flash-lite"]
_gemini_working: dict[str, str] = {}  # configured name -> model that last worked
_gemini_discovered: list[str] | None = None


def _model_unavailable(e) -> bool:
    code = getattr(e, "code", None)
    msg = (getattr(e, "message", None) or str(e)).lower()
    if code == 404:
        return True
    # Paid-only models answer free keys with a zero quota rather than a 404.
    return code in (400, 403, 429) and ("limit: 0" in msg or "not available" in msg or "not supported" in msg
                                        or "is not found" in msg or "free tier" in msg and "model" in msg)


def _discover_gemini_models(client) -> list[str]:
    """Ask the API which text models this key can call, best Flash models first."""
    global _gemini_discovered
    if _gemini_discovered is not None:
        return _gemini_discovered
    found = []
    try:
        for m in client.models.list():
            name = (getattr(m, "name", "") or "").removeprefix("models/")
            actions = getattr(m, "supported_actions", None) or []
            if not name.startswith("gemini") or (actions and "generateContent" not in actions):
                continue
            if any(t in name for t in ("image", "tts", "audio", "live", "embed", "vision", "robotics", "computer")):
                continue
            found.append(name)
    except Exception as e:  # noqa: BLE001
        log.warning("Could not list Gemini models: %s", e)

    def rank(name: str):
        ver = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
        v = float(ver.group(1)) if ver else 0.0
        kind = 0 if "flash" in name and "lite" not in name else 1 if "lite" in name else 2  # pro is slow on free
        return (kind, "preview" in name or "exp" in name, -v, len(name))

    _gemini_discovered = sorted(set(found), key=rank)
    if _gemini_discovered:
        log.info("Gemini models available to this key: %s", ", ".join(_gemini_discovered[:8]))
    return _gemini_discovered


def _run_gemini(system: str, messages: list[dict], model: str, max_tokens: int, use_search: bool,
                json_mode: bool = False) -> LLMResult:
    from google.genai import errors

    client = _gemini_client()
    tried: list[str] = []
    first = _gemini_working.get(model, model)
    candidates = [first, model] + GEMINI_FALLBACK_MODELS
    discovered = False
    i = 0
    while i < len(candidates):
        name = candidates[i]
        i += 1
        if name in tried:
            continue
        tried.append(name)
        try:
            result = _run_gemini_model(client, errors, system, messages, name, max_tokens, use_search, json_mode)
        except _ModelUnavailable as e:
            log.warning("Gemini model %s unavailable (%s); trying another", name, str(e)[:160])
            if i >= len(candidates) and not discovered:
                discovered = True
                candidates += _discover_gemini_models(client)  # last resort: whatever this key can use
            continue
        if name != model:
            _gemini_working[model] = name
            log.info("Using Gemini model %s (configured %s is unavailable)", name, model)
        return result
    raise LLMError(f"No Gemini model worked for this key (tried {', '.join(tried[:6])}). Set GEMINI_MODEL to a "
                   "model listed in Google AI Studio.")


def _run_gemini_model(client, errors, system: str, messages: list[dict], model: str, max_tokens: int,
                      use_search: bool, json_mode: bool = False) -> LLMResult:
    from google.genai import types

    contents = _to_gemini_contents(messages)
    search = use_search and settings.web_search_enabled
    started = time.monotonic()
    search_unavailable = False

    def call(with_search: bool):
        config = types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=max(max_tokens, 8000),
            tools=[types.Tool(google_search=types.GoogleSearch())] if with_search else None,
            # JSON mode only without tools: the reply is then guaranteed to be a JSON object and the model cannot
            # emit (malformed) function calls.
            response_mime_type="application/json" if (json_mode and not with_search) else None,
        )
        return client.models.generate_content(model=model, contents=contents, config=config)

    try:
        resp = call(search)
    except errors.APIError as e:
        if _model_unavailable(e) and getattr(e, "code", None) == 404:
            raise _ModelUnavailable(getattr(e, "message", "") or str(e)) from e
        # Free-tier projects may have little or no Google Search grounding quota: retry once without search.
        if search and getattr(e, "code", None) in (400, 429) and "key" not in (getattr(e, "message", "") or "").lower():
            log.warning("Gemini search grounding refused (%s); retrying without search", getattr(e, "code", None))
            search_unavailable = True
            try:
                resp = call(False)
            except errors.APIError as e2:
                if _model_unavailable(e2):
                    raise _ModelUnavailable(getattr(e2, "message", "") or str(e2)) from e2
                raise _gemini_error(e2) from e2
            except Exception as e2:  # noqa: BLE001
                raise LLMError(f"Could not reach Gemini: {e2}", kind="unavailable") from e2
        elif _model_unavailable(e):
            raise _ModelUnavailable(getattr(e, "message", "") or str(e)) from e
        else:
            raise _gemini_error(e) from e
    except Exception as e:  # noqa: BLE001  network, proxy or transport failure (the SDK's transports vary)
        log.exception("Gemini request failed")
        raise LLMError(f"Could not reach Gemini: {e}", kind="unavailable") from e

    def text_and_reason(r) -> tuple[str, str]:
        try:
            t = r.text or ""
        except Exception:  # noqa: BLE001  (blocked or empty candidates)
            t = ""
        try:
            why = str(r.candidates[0].finish_reason or "")
        except Exception:  # noqa: BLE001
            why = ""
        return t, why

    text, reason = text_and_reason(resp)
    # The search tool sometimes ends a turn with no text (MALFORMED_FUNCTION_CALL and similar tool glitches).
    # Retry once with search, then once without it; safety blocks are not retried.
    retries = [True, False] if search_unavailable is False and search else [False]
    for with_search in retries:
        if text.strip() or any(k in reason.upper() for k in ("SAFETY", "BLOCKLIST", "PROHIBITED", "SPII", "RECITATION")):
            break
        log.warning("Gemini returned no text (%s); retrying %s search", reason or "empty", "with" if with_search else "without")
        try:
            resp = call(with_search)
        except errors.APIError as e:
            if _model_unavailable(e):
                raise _ModelUnavailable(getattr(e, "message", "") or str(e)) from e
            raise _gemini_error(e) from e
        except Exception as e:  # noqa: BLE001
            raise LLMError(f"Could not reach Gemini: {e}", kind="unavailable") from e
        if not with_search:
            search_unavailable = True
        text, reason = text_and_reason(resp)
    if not text.strip():
        if any(k in reason.upper() for k in ("SAFETY", "BLOCKLIST", "PROHIBITED", "SPII")):
            raise LLMError(f"Gemini declined to answer ({reason}). Rephrase the case details and try again.")
        # Repeated empty answers: let the backup provider (if any) take over.
        raise LLMError(f"Gemini returned no text{f' ({reason})' if reason else ''} after retrying. Please try again.",
                       kind="unavailable")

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


# ------------------------------------------------------------------------------------------ Groq (fallback)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
CHARS_PER_TOKEN = 3.2  # conservative estimate for English legal text and JSON
GROQ_COMPACT_NOTE = (
    "\n\nOUTPUT BUDGET: you are a backup model with a small token budget. Keep the answer short. If a JSON object "
    "is requested, keep every string brief, give at most 3 items per list, and still return the complete object "
    "with every top-level key."
)
TRIM_MARK = "\n\n[...trimmed to fit the backup model's limit...]\n\n"


def _groq_text(messages: list[dict]) -> tuple[list[dict], list[str]]:
    """Flatten Anthropic-style blocks to plain text. PDFs become extracted text; images are skipped."""
    from .documents import extract_text

    out, skipped = [], []
    for m in messages:
        content = m.get("content")
        if isinstance(content, str):
            out.append({"role": m["role"], "content": content})
            continue
        parts, last_label = [], ""
        for block in content or []:
            btype = block.get("type") if isinstance(block, dict) else None
            if btype == "text":
                parts.append(block["text"])
                if block["text"].startswith("<<"):
                    last_label = block["text"].strip("<>").split(":")[0]
            elif btype == "document":
                text = extract_text(base64.b64decode(block["source"]["data"]), "pdf")
                if text:
                    parts.append(f"<document_text>\n{text}\n</document_text>")
                else:
                    parts.append("(scanned PDF: the backup model cannot read it)")
                    skipped.append(last_label or "PDF")
            elif btype == "image":
                parts.append("(image: the backup model cannot read images)")
                skipped.append(last_label or "image")
        out.append({"role": m["role"], "content": "\n\n".join(parts)})
    return out, skipped


def _fit_to_budget(system: str, convo: list[dict], max_tokens: int) -> tuple[str, list[dict], int]:
    """Size the request so prompt + reply fit the per-minute token limit.

    Trims the longest part (system prompt or a message) from the middle, keeping its start and end, until the
    estimate fits with room for a useful reply. Returns (system, convo, reply_tokens).
    """
    budget = max(2000, settings.groq_tokens_per_minute - 300)
    min_reply = min(max_tokens, max(1200, budget // 2))
    parts = [system] + [m["content"] for m in convo]

    def est() -> int:
        return int(sum(len(p) for p in parts) / CHARS_PER_TOKEN) + 20 * len(parts)

    for _ in range(6):
        over = est() + min_reply - budget
        if over <= 0:
            break
        i = max(range(len(parts)), key=lambda k: len(parts[k]))
        text = parts[i]
        keep = max(400, len(text) - int(over * CHARS_PER_TOKEN) - len(TRIM_MARK) - 50)
        if keep >= len(text):
            break
        head = int(keep * 0.6)
        parts[i] = text[:head] + TRIM_MARK + text[len(text) - (keep - head):]
    convo = [{**m, "content": parts[k + 1]} for k, m in enumerate(convo)]
    return parts[0], convo, max(256, min(max_tokens, budget - est()))


def _run_groq(system: str, messages: list[dict], model: str, max_tokens: int, use_search: bool) -> LLMResult:
    import httpx

    convo, skipped = _groq_text(messages)
    system, convo, reply_tokens = _fit_to_budget(system + GROQ_COMPACT_NOTE, convo, max_tokens)
    body = {"model": model, "messages": [{"role": "system", "content": system}] + convo,
            "max_completion_tokens": reply_tokens, "temperature": 0.3}
    if model.startswith("openai/gpt-oss"):
        body["reasoning_effort"] = "low"  # reasoning tokens count against the same small budget
    started = time.monotonic()
    try:
        resp = httpx.post(GROQ_URL, json=body, timeout=180,
                          headers={"Authorization": f"Bearer {settings.groq_api_key.strip()}"})
    except Exception as e:  # noqa: BLE001  network, proxy or transport failure
        log.exception("Groq request failed")
        raise LLMError(f"Could not reach Groq: {e}", kind="unavailable") from e
    if resp.status_code != 200:
        try:
            msg = resp.json().get("error", {}).get("message", "") or resp.text[:300]
        except ValueError:
            msg = resp.text[:300]
        if resp.status_code in (401, 403):
            raise LLMError("The Groq API key is invalid. Check GROQ_API_KEY.")
        if resp.status_code in (413, 429):
            wait = resp.headers.get("retry-after")
            raise LLMError("Groq's free-tier limit was reached" + (f"; try again in {wait} seconds." if wait else
                           ". Wait a minute and try again."), kind="limit")
        raise LLMError(f"Groq error ({resp.status_code}): {msg}",
                       kind="unavailable" if resp.status_code >= 500 else "error")
    data = resp.json()
    try:
        text = data["choices"][0]["message"].get("content") or ""
    except (KeyError, IndexError):
        text = ""
    if not text.strip():
        raise LLMError("The backup AI returned no text. Please try again.")
    usage = data.get("usage") or {}
    return LLMResult(
        text=text.strip(), sources=[], cited=[], model=model, provider="groq",
        search_unavailable=use_search and settings.web_search_enabled, skipped_files=skipped,
        input_tokens=usage.get("prompt_tokens", 0) or 0, output_tokens=usage.get("completion_tokens", 0) or 0,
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
