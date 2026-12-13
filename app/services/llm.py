"""Claude client: tool loop with server-side web search, JSON parsing, source collection."""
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
    sources: list[dict] = field(default_factory=list)  # [{"url", "title"}] retrieved by web search
    cited: list[dict] = field(default_factory=list)  # [{"url", "title", "cited_text"}] citations on text
    model: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    duration_ms: int = 0


def _client():
    import anthropic

    return anthropic.Anthropic(api_key=settings.anthropic_api_key, timeout=600, max_retries=2)


def _web_search_tool() -> dict:
    tool = {"type": "web_search_20250305", "name": "web_search", "max_uses": settings.web_search_max_uses,
            "user_location": {"type": "approximate", "country": "IN", "timezone": "Asia/Kolkata"}}
    if settings.allowed_domains:
        tool["allowed_domains"] = settings.allowed_domains
    return tool


def run(system: str, messages: list[dict], model: str, max_tokens: int, use_search: bool = True) -> LLMResult:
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
        text="".join(texts).strip(),
        sources=list(sources.values()),
        cited=list(cited.values()),
        model=model,
        input_tokens=in_tok,
        output_tokens=out_tok,
        duration_ms=int((time.monotonic() - started) * 1000),
    )


_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def parse_json_object(text: str) -> dict:
    """Extract the JSON object from model text (tolerates fences or stray prose)."""
    cleaned = _FENCE.sub("", text.strip())
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("No JSON object found in model output.")
    return json.loads(cleaned[start:end + 1])


def repair_json(broken: str) -> dict:
    """One cheap retry: ask a fast model to return the same content as valid JSON."""
    result = run(
        system="You convert text into one valid JSON object. Output only the JSON object, nothing else.",
        messages=[{"role": "user", "content": f"Fix this into valid JSON, keeping all content:\n\n{broken[:60000]}"}],
        model=settings.chat_model,
        max_tokens=settings.analysis_max_tokens,
        use_search=False,
    )
    return parse_json_object(result.text)
