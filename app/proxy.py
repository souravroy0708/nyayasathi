"""Outbound proxy setup. Free PythonAnywhere accounts reach the internet only through http://proxy.server:3128.

Bash consoles get HTTPS_PROXY from PythonAnywhere, but the ASGI website process may not, and then every AI call
fails with "[Errno 101] Network is unreachable". httpx (used by the Gemini, Anthropic and Groq clients) reads
HTTPS_PROXY from the environment, so setting it once at startup is enough.
"""
import logging
import os
import socket

log = logging.getLogger("nyayasathi.proxy")
PYTHONANYWHERE_PROXY = "http://proxy.server:3128"
_ENV_KEYS = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy")


def _on_pythonanywhere() -> bool:
    if any(os.environ.get(k) for k in ("PYTHONANYWHERE_DOMAIN", "PYTHONANYWHERE_SITE")):
        return True
    old = socket.getdefaulttimeout()
    try:
        socket.setdefaulttimeout(2)
        socket.gethostbyname("proxy.server")  # this name only resolves inside PythonAnywhere
        return True
    except OSError:
        return False
    finally:
        socket.setdefaulttimeout(old)


def configure_outbound_proxy(setting: str) -> str:
    """Set the proxy environment variables if needed. Returns the proxy in use, or "" for a direct connection."""
    setting = (setting or "auto").strip()
    existing = next((os.environ[k] for k in _ENV_KEYS if os.environ.get(k)), "")
    if setting.lower() in ("off", "none", "false", "0"):
        return existing
    if setting.lower() == "auto":
        if existing:
            return existing
        if not _on_pythonanywhere():
            return ""
        setting = PYTHONANYWHERE_PROXY
    for key in _ENV_KEYS:
        os.environ[key] = setting
    no_proxy = {h for h in os.environ.get("NO_PROXY", "").split(",") if h} | {"localhost", "127.0.0.1"}
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = ",".join(sorted(no_proxy))
    log.info("Outbound requests use proxy %s", setting)
    return setting
