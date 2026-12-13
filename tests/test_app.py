"""End-to-end API tests in demo mode (no API key needed)."""
import io
import os
import tempfile

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["UPLOAD_DIR"] = f"{_tmp}/uploads"
os.environ["ANTHROPIC_API_KEY"] = ""

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services.verifier import normalize_url, verify  # noqa: E402

H = {"X-Requested-With": "fetch"}


def _client():
    return TestClient(app)


def _register(c, email="adv@example.in"):
    r = c.post("/api/auth/register", json={"name": "Adv Test", "email": email, "password": "supersecret1"}, headers=H)
    assert r.status_code == 201, r.text
    return r


def test_health_and_pages():
    with _client() as c:
        assert c.get("/healthz").json()["status"] == "ok"
        assert c.get("/").status_code == 200
        assert c.get("/login").status_code == 200
        assert c.get("/app", follow_redirects=False).status_code == 302


def test_csrf_header_required():
    with _client() as c:
        r = c.post("/api/auth/login", json={"email": "x@y.in", "password": "x"})
        assert r.status_code == 403


def test_full_flow_demo_mode():
    with _client() as c:
        _register(c)
        assert c.get("/api/auth/me").json()["email"] == "adv@example.in"

        m = c.post("/api/matters", json={"title": "State v. Client", "side": "defence", "offence_date": "2026-03-10"}, headers=H).json()
        mid = m["id"]

        r = c.post(f"/api/matters/{mid}/analyses", headers=H)
        assert r.status_code == 400  # nothing to analyse yet

        c.patch(f"/api/matters/{mid}", json={"narrative": "Client took money for goods, supplier failed, FIR for cheating."}, headers=H)
        files = {"files": ("fir.txt", io.BytesIO(b"FIR No 12/2026 PS Madhapur. Sections 318(4), 316(2) BNS."), "text/plain")}
        up = c.post(f"/api/matters/{mid}/documents", files=files, headers=H)
        assert up.status_code == 201 and up.json()[0]["has_text"]

        bad = c.post(f"/api/matters/{mid}/documents", files={"files": ("x.exe", io.BytesIO(b"MZ..."), "application/x-msdownload")}, headers=H)
        assert bad.status_code == 415

        a = c.post(f"/api/matters/{mid}/analyses", headers=H)
        assert a.status_code == 202, a.text  # background job started
        job = a.json()
        assert job["status"] == "pending" and job["version"] == 1
        body = c.get(f"/api/analyses/{job['id']}").json()  # TestClient runs background tasks before returning
        assert body["status"] == "done", body
        assert body["is_demo"] and body["output"]["applicable_law"]
        assert body["verification"]["counts"]["no_source"] >= 1

        chat = c.post(f"/api/matters/{mid}/chat", json={"question": "What about bail?"}, headers=H)
        assert chat.status_code == 200 and len(chat.json()) == 2

        full = c.get(f"/api/matters/{mid}").json()
        assert full["latest_analysis"]["version"] == 1 and len(full["messages"]) == 2

        md = c.get(f"/api/matters/{mid}/export.md")
        assert md.status_code == 200 and "# Case brief" in md.text

        assert c.delete(f"/api/matters/{mid}", headers=H).status_code == 204


def test_tenant_isolation():
    with _client() as a, _client() as b:
        _register(a, "a@example.in")
        mid = a.post("/api/matters", json={"title": "Private"}, headers=H).json()["id"]
        _register(b, "b@example.in")
        assert b.get(f"/api/matters/{mid}").status_code == 404
        assert b.get("/api/matters").json() == []


def test_verifier():
    out = {
        "applicable_law": [
            {"act": "BNS", "section": "318(4)", "sources": ["https://www.indiacode.nic.in/x/"]},
            {"act": "IPC", "section": "420", "sources": ["https://made-up.example/y"]},
        ],
        "precedents": [{"name": "Some v. Case", "sources": []}],
    }
    v = verify(out, [{"url": "https://indiacode.nic.in/x"}], offence_date="2026-01-01")
    assert out["applicable_law"][0]["_check"]["status"] == "verified"
    assert out["applicable_law"][1]["_check"]["status"] == "unverified"
    assert v["counts"] == {"verified": 1, "site_match": 0, "unverified": 1, "no_source": 1}
    assert any("IPC s.420" in w for w in v["warnings"])
    assert normalize_url("https://WWW.Example.com/a/") == "example.com/a"
