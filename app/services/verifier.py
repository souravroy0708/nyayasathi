"""Deterministic checks run on every analysis before the advocate sees it.

1. Citation gate: a source URL counts as verified only if web search actually retrieved it in this run.
   When the provider only reports the website of each result (Gemini's redirect links), a cited URL on a
   searched website is labelled "site_match": weaker than verified, stronger than unverified.
2. Law-era check: BNS for offences before 1 July 2024 (or IPC after) is flagged.
3. Unsupported items: sections and precedents with no verified source are marked for manual checking.
"""
from datetime import date
from urllib.parse import urlsplit

BNS_COMMENCEMENT = date(2024, 7, 1)


def normalize_url(url: str) -> str:
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return url.strip().lower()
    host = parts.netloc.lower().removeprefix("www.")
    path = parts.path.rstrip("/")
    query = f"?{parts.query}" if parts.query else ""
    return f"{host}{path}{query}"


def _host(url: str) -> str:
    try:
        return urlsplit(url.strip()).netloc.lower().removeprefix("www.")
    except ValueError:
        return ""


def _on_site(host: str, domains: set[str]) -> bool:
    return bool(host) and any(host == d or host.endswith("." + d) for d in domains)


def _check_sources(item: dict, retrieved: set[str], domains: set[str] | None = None) -> dict:
    raw = item.get("sources")
    raw = [raw] if isinstance(raw, str) else (raw if isinstance(raw, list) else [])
    urls = [u for u in raw if isinstance(u, str) and u.strip()]
    verified = [u for u in urls if normalize_url(u) in retrieved]
    site = [u for u in urls if domains and _on_site(_host(u), domains)]
    if verified:
        status = "verified"
    elif site:
        status = "site_match"  # the website was searched in this run, but the exact page can't be confirmed
        verified = site
    elif urls:
        status = "unverified"  # model gave URLs it did not retrieve in this run
    else:
        status = "no_source"
    item["sources"] = urls
    item["_check"] = {"status": status, "verified_sources": verified}
    return item


def _parse_date(value: str) -> date | None:
    try:
        return date.fromisoformat((value or "").strip()[:10])
    except ValueError:
        return None


def verify(output: dict, retrieved_sources: list[dict], offence_date: str = "") -> dict:
    output = output if isinstance(output, dict) else {}
    retrieved = {normalize_url(s["url"]) for s in retrieved_sources if isinstance(s, dict) and s.get("url")}
    domains = {str(s["domain"]).removeprefix("www.") for s in retrieved_sources if isinstance(s, dict) and s.get("domain")}

    def items(value) -> list[dict]:
        return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []
    warnings: list[str] = []
    counts = {"verified": 0, "site_match": 0, "unverified": 0, "no_source": 0}

    def tally(item: dict) -> None:
        counts[item["_check"]["status"]] += 1

    for law in items(output.get("applicable_law")):
        tally(_check_sources(law, retrieved, domains))

    for prec in items(output.get("precedents")):
        tally(_check_sources(prec, retrieved, domains))
        if prec["_check"]["status"] != "verified":
            warnings.append(f"Precedent not confirmed by a retrieved source: {prec.get('name', '(unnamed)')}. Check before relying on it.")

    for side in ("opponent_view", "client_view"):
        view = output.get(side)
        for arg in items(view.get("arguments") if isinstance(view, dict) else None):
            _check_sources(arg, retrieved, domains)

    off = _parse_date(offence_date)
    if off:
        for law in items(output.get("applicable_law")):
            act = str(law.get("act", "")).strip().upper()
            if off < BNS_COMMENCEMENT and act == "BNS":
                warnings.append(f"BNS s.{law.get('section')} cited, but the offence date ({off}) is before 1 July 2024: the IPC applies to the offence.")
            if off >= BNS_COMMENCEMENT and act == "IPC":
                warnings.append(f"IPC s.{law.get('section')} cited for an offence dated {off}, on or after 1 July 2024: the BNS applies.")

    total = sum(counts.values())
    return {
        "counts": counts,
        "verified_ratio": round(counts["verified"] / total, 2) if total else 0.0,
        "warnings": warnings,
        "retrieved_source_count": len(retrieved),
    }
