#!/usr/bin/env python3
"""Builds the static documentation site in /docs (GitHub Pages).

Usage:  python scripts/build_docs.py
Edit page content in scripts/docs_pages.py; shared layout, navigation and search live here.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from docs_pages import LIVE_URL, ORG, PAGES, REPO_URL, SITE_NAME  # noqa: E402

NAV = [
    ("Get started", ["introduction", "quickstart"]),
    ("Product", ["features", "demo", "how-it-works"]),
    ("Engineering", ["architecture", "api", "deployment"]),
    ("Trust", ["security", "compliance"]),
    ("Project", ["roadmap", "faq", "changelog"]),
]
ORDER = [slug for _, slugs in NAV for slug in slugs]

LOGO = ('<svg viewBox="0 0 64 64" width="26" height="26" aria-hidden="true"><path d="M32 10v40M18 52h28M12 20h40'
        'M19 20l-7 15a8 4.5 0 0 0 14 0zM45 20l-7 15a8 4.5 0 0 0 14 0z" stroke="currentColor" stroke-width="3.4" '
        'fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
ICON = {
    "menu": '<svg viewBox="0 0 24 24" width="22" height="22"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "search": '<svg viewBox="0 0 24 24" width="18" height="18"><circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="2" fill="none"/><path d="M16 16l4 4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "theme": '<svg viewBox="0 0 24 24" width="19" height="19"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" stroke="currentColor" stroke-width="1.9" fill="none" stroke-linejoin="round"/></svg>',
    "github": '<svg viewBox="0 0 24 24" width="19" height="19"><path fill="currentColor" d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.8c-2.8.6-3.4-1.2-3.4-1.2-.5-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.4 1.1 3 .8.1-.6.3-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5a3.9 3.9 0 0 1 1-2.7 3.6 3.6 0 0 1 .1-2.7s.8-.3 2.8 1a9.6 9.6 0 0 1 5 0c1.9-1.3 2.8-1 2.8-1 .5 1.4.2 2.4.1 2.7a3.9 3.9 0 0 1 1 2.7c0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0 0 12 2z"/></svg>',
}

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#13296b">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230b1020'/%3E%3Cpath d='M32 12v38M18 50h28M14 22h36M20 22l-7 14a8 4 0 0 0 14 0zM44 22l-7 14a8 4 0 0 0 14 0z' stroke='%23f5b544' stroke-width='3' fill='none' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
<script>(function(){{try{{var t=localStorage.getItem('ns-docs-theme');}}catch(e){{}}if(!t){{t=window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';}}document.documentElement.dataset.theme=t;}})();</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;1,9..144,600&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/docs.css?v={v}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def header(active: str) -> str:
    tops = [("index", "Overview", "index.html"), ("features", "Product", "features.html"),
            ("demo", "Demo", "demo.html"), ("api", "Developers", "api.html"), ("roadmap", "Roadmap", "roadmap.html")]
    links = "".join(
        f'<a href="{u}" class="{"active" if active == s or (s == "api" and active in ("architecture", "deployment")) else ""}">{t}</a>'
        for s, t, u in tops)
    return f"""<header class="site-header">
  <button class="icon-btn menu-btn" id="menu-btn" aria-label="Open navigation">{ICON['menu']}</button>
  <a class="brand" href="index.html">{LOGO}<span>Nyaya<b>Sathi</b></span><span class="by">by <svg class="xv-mark" viewBox="36 36 208 208" aria-hidden="true"><path class="xa" d="M40 40H96L135.8 98.5L108 140ZM108 140L135.8 181.5L96 240H40Z"/><path class="xb" d="M240 40H184L116 140L184 240H240L172 140Z"/></svg> {ORG['name']}</span><span class="tag">Docs</span></a>
  <nav class="top-links" aria-label="Primary">{links}</nav>
  <div class="header-spacer"></div>
  <button class="search-btn" id="search-btn" aria-label="Search docs">{ICON['search']}<span>Search docs</span><kbd>/</kbd></button>
  <button class="icon-btn" id="theme-btn" aria-label="Toggle dark mode" title="Toggle dark mode">{ICON['theme']}</button>
  <a class="icon-btn gh-link" href="{REPO_URL}" aria-label="GitHub repository" title="GitHub">{ICON['github']}</a>
  <a class="btn primary sm live-btn" href="{LIVE_URL}" target="_blank" rel="noopener"><span class="live-dot" aria-hidden="true"></span>Live app</a>
</header>
"""


def sidebar(active: str) -> str:
    groups = []
    for name, slugs in NAV:
        items = []
        for s in slugs:
            p = PAGES[s]
            nb = f'<span class="nb">{p["badge"]}</span>' if p.get("badge") else ""
            cls = ' class="active" aria-current="page"' if s == active else ""
            items.append(f'<a href="{s}.html"{cls}>{html.escape(p["nav"])}{nb}</a>')
        groups.append(f'<div class="nav-group"><h4>{name}</h4>{"".join(items)}</div>')
    return f'<aside class="sidebar" id="sidebar" aria-label="Documentation">{"".join(groups)}</aside><div class="scrim" id="scrim" hidden></div>'


SEARCH_DIALOG = """<div class="search-dialog" id="search-dialog" hidden role="dialog" aria-modal="true" aria-label="Search">
  <div class="search-panel"><input id="search-input" type="search" placeholder="Search the docs" autocomplete="off" aria-label="Search the docs"><ul class="search-results" id="search-results"></ul></div>
</div>"""

FOOTER = f"""<footer class="site-footer"><div class="inner org">
  <div class="org-about"><strong>{SITE_NAME}</strong> is a product of <a href="{ORG['url']}">{ORG['legal']}</a>. {ORG['tagline']}.
    <br><a href="{ORG['url']}">Visit xentovia.ai ↗</a></div>
  <div><h5>Product</h5><a href="{LIVE_URL}">Live app</a><a href="introduction.html">Introduction</a><a href="demo.html">Demo</a><a href="api.html">API</a><a href="changelog.html">Changelog</a><a href="{REPO_URL}">GitHub</a></div>
  <div><h5>Company</h5><a href="{ORG['url']}">About {ORG['name']}</a><a href="{ORG['security']}">Security</a><a href="{ORG['privacy']}">Privacy</a><a href="{ORG['terms']}">Terms</a><a href="{ORG['linkedin']}">LinkedIn</a></div>
  <div><h5>Contact</h5><a href="mailto:{ORG['email']}">{ORG['email']}</a><a href="tel:+918065535500">{ORG['phone']}</a><address>{ORG['address']}</address></div>
</div><div class="inner bottom"><span>© 2026 {ORG['legal']}. All rights reserved.</span><span>Not legal advice. Advocates must verify every authority before relying on it.</span></div></footer>"""


def scripts(extra: list[str]) -> str:
    tags = ['<script src="assets/js/search-index.js?v={v}"></script>', '<script src="assets/js/docs.js?v={v}" defer></script>']
    tags += [f'<script src="assets/js/{e}?v={{v}}" defer></script>' for e in extra]
    return "\n".join(tags)


def pager(slug: str) -> str:
    i = ORDER.index(slug)
    prev_s = ORDER[i - 1] if i > 0 else None
    next_s = ORDER[i + 1] if i < len(ORDER) - 1 else None
    out = '<nav class="pager" aria-label="Pagination">'
    if prev_s:
        out += f'<a class="prev" href="{prev_s}.html"><small>Previous</small>{html.escape(PAGES[prev_s]["nav"])}</a>'
    if next_s:
        out += f'<a class="next" href="{next_s}.html"><small>Next</small>{html.escape(PAGES[next_s]["nav"])}</a>'
    return out + "</nav>"


def group_of(slug: str) -> str:
    return next(name for name, slugs in NAV if slug in slugs)


def build_page(slug: str, version: str) -> str:
    p = PAGES[slug]
    title = f'{p["title"]} · {SITE_NAME} Docs'
    head = HEAD.format(title=html.escape(title), desc=html.escape(p["desc"]), v=version)
    toc = p.get("toc", True)
    wide = " wide" if p.get("wide") else ""
    toc_html = '<aside class="toc" id="toc" aria-label="On this page"><h4>On this page</h4><ul id="toc-list"></ul></aside>' if toc else ""
    body = f"""{header(slug)}
<div class="shell{'' if toc else ' no-toc'}">
{sidebar(slug)}
<main class="content{wide}" id="main"><div class="content-inner">
  <div class="breadcrumbs"><a href="index.html">Docs</a> › {group_of(slug)}</div>
  <h1>{p['title']}</h1>
  {f'<p class="lede">{p["lede"]}</p>' if p.get('lede') else ''}
  <div class="meta-line"><span>Updated {p.get('updated', '13 Dec 2026')}</span><span>{p.get('read', '5 min read')}</span><span>Applies to v0.1</span></div>
  {p['body']}
  {pager(slug)}
  <div class="feedback">Found something wrong on this page? <a href="{REPO_URL}/issues/new?title=Docs:%20{slug}">Open an issue</a> or <a href="{REPO_URL}/edit/main/scripts/docs_pages.py">suggest an edit</a>.</div>
</div></main>
{toc_html}
</div>
{FOOTER}
{SEARCH_DIALOG}
{scripts(p.get('scripts', [])).replace('{v}', version)}
</body>
</html>
"""
    return head + body


def build_home(version: str) -> str:
    p = PAGES["index"]
    head = HEAD.format(title=html.escape(f"{SITE_NAME} · Two-sided, cited case analysis for Indian advocates"), desc=html.escape(p["desc"]), v=version)
    return head + header("index") + f"""<main id="main">{p['body']}</main>
{FOOTER}
{SEARCH_DIALOG}
{scripts([]).replace('{v}', version)}
</body>
</html>
"""


def build_404(version: str) -> str:
    head = HEAD.format(title=f"Page not found · {SITE_NAME} Docs", desc="Page not found", v=version)
    return head + header("") + f"""<main id="main" class="section"><div class="inner" style="max-width:640px;text-align:center;padding:60px 0">
<p class="eyebrow">404</p><h1 style="font-size:2.4rem;margin:16px 0">This page is not in the record.</h1>
<p class="muted">The link may be old or mistyped. Try search, or start from the overview.</p>
<p style="margin-top:24px"><a class="btn primary" href="index.html">Go to overview</a> <a class="btn secondary" href="demo.html">Try the demo</a></p>
</div></main>{FOOTER}{SEARCH_DIALOG}{scripts([]).replace('{v}', version)}</body></html>"""


def search_index() -> list[dict]:
    entries = []
    for slug, p in PAGES.items():
        url = "index.html" if slug == "index" else f"{slug}.html"
        title = p.get("nav", p["title"]) if slug != "index" else "Overview"
        entries.append({"t": title, "u": url, "p": title, "k": p["desc"], "h": 0})
        for m in re.finditer(r"<h([23])(?: id=\"([^\"]+)\")?[^>]*>(.*?)</h\1>", p["body"], re.S):
            text = re.sub(r"<[^>]+>", "", m.group(3)).strip()
            if not text or slug == "index":
                continue
            anchor = m.group(2) or re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", text.lower()).strip())[:60]
            entries.append({"t": text, "u": f"{url}#{anchor}", "p": title, "k": "", "h": 1})
    return entries


def main() -> None:
    version = "5"  # bump to bust browser caches after changing CSS/JS
    DOCS.mkdir(exist_ok=True)
    (DOCS / ".nojekyll").write_text("")
    for slug in PAGES:
        out = build_home(version) if slug == "index" else build_page(slug, version)
        (DOCS / ("index.html" if slug == "index" else f"{slug}.html")).write_text(out, encoding="utf-8")
    (DOCS / "404.html").write_text(build_404(version), encoding="utf-8")
    idx = json.dumps(search_index(), ensure_ascii=False, separators=(",", ":"))
    (DOCS / "assets" / "js" / "search-index.js").write_text(f"window.NS_SEARCH_INDEX={idx};\n", encoding="utf-8")
    print(f"Built {len(PAGES)} pages + 404 into {DOCS}")


if __name__ == "__main__":
    main()
