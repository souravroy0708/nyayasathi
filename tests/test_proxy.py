"""Outbound proxy: PythonAnywhere free accounts reach the internet only through proxy.server:3128."""
import pytest

from app import proxy

KEYS = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "NO_PROXY", "no_proxy",
        "PYTHONANYWHERE_DOMAIN", "PYTHONANYWHERE_SITE")


@pytest.fixture
def clean_env(monkeypatch):
    for k in KEYS:
        monkeypatch.delenv(k, raising=False)
    return monkeypatch


def test_auto_on_pythonanywhere_sets_proxy(clean_env):
    clean_env.setattr(proxy, "_on_pythonanywhere", lambda: True)
    assert proxy.configure_outbound_proxy("auto") == "http://proxy.server:3128"
    import os
    assert os.environ["HTTPS_PROXY"] == os.environ["http_proxy"] == "http://proxy.server:3128"
    assert "localhost" in os.environ["NO_PROXY"]


def test_auto_elsewhere_is_direct(clean_env):
    clean_env.setattr(proxy, "_on_pythonanywhere", lambda: False)
    assert proxy.configure_outbound_proxy("auto") == ""
    import os
    assert "HTTPS_PROXY" not in os.environ


def test_existing_proxy_is_kept(clean_env):
    clean_env.setenv("HTTPS_PROXY", "http://corp:8080")
    clean_env.setattr(proxy, "_on_pythonanywhere", lambda: True)
    assert proxy.configure_outbound_proxy("auto") == "http://corp:8080"


def test_explicit_and_off(clean_env):
    assert proxy.configure_outbound_proxy("http://p:1") == "http://p:1"
    clean_env.delenv("HTTPS_PROXY"); clean_env.delenv("https_proxy"); clean_env.delenv("HTTP_PROXY"); clean_env.delenv("http_proxy")
    clean_env.setattr(proxy, "_on_pythonanywhere", lambda: True)
    assert proxy.configure_outbound_proxy("off") == ""


def test_pythonanywhere_env_detection(clean_env):
    clean_env.setenv("PYTHONANYWHERE_DOMAIN", "pythonanywhere.com")
    assert proxy._on_pythonanywhere()
