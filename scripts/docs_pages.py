"""Content for the NyayaSathi documentation site. Each page: nav label, title, description, body HTML.

Change REPO_URL to your GitHub repository, then run:  python scripts/build_docs.py
"""

SITE_NAME = "NyayaSathi"
REPO_URL = "https://github.com/souravroy0708/nyayasathi"
LIVE_URL = "https://xentovia.pythonanywhere.com/"
ORG = {
    "name": "Xentovia", "legal": "Xentovia Tech Private Limited", "tagline": "Agentic AI for Enterprise",
    "url": "https://xentovia.ai/", "email": "sales@xentovia.ai", "phone": "+91 80 6553 5500",
    "address": "Plot 77, BHIVE Premium Whitefield Campus, 6th Road, near JBR Tech Park, Whitefield, Bengaluru, Karnataka 560066",
    "linkedin": "https://www.linkedin.com/company/xentovia-ai",
    "privacy": "https://xentovia.ai/privacy/", "terms": "https://xentovia.ai/terms/", "security": "https://xentovia.ai/security/",
}

I_NOTE = '<svg class="ci" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9.5" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M12 11v6M12 7.5v.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
I_WARN = '<svg class="ci" viewBox="0 0 24 24"><path d="M12 3l10 18H2z" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round"/><path d="M12 10v5M12 18v.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
I_TIP = '<svg class="ci" viewBox="0 0 24 24"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round"/></svg>'


def callout(kind: str, html: str) -> str:
    icon = {"note": I_NOTE, "warn": I_WARN, "tip": I_TIP}[kind]
    return f'<div class="callout {kind}">{icon}<div>{html}</div></div>'


def ic(path: str) -> str:
    return f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{path}</svg>'


IC = {
    "mic": ic('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>'),
    "scale": ic('<path d="M12 4v16M7 20h10M4 8h16M7 8l-3 6a3 2 0 0 0 6 0zM17 8l-3 6a3 2 0 0 0 6 0z"/>'),
    "shield": ic('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>'),
    "clock": ic('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    "chat": ic('<path d="M4 5h16v11H8l-4 4z"/>'),
    "doc": ic('<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>'),
    "code": ic('<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13 6l-2 12"/>'),
    "layers": ic('<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>'),
    "rocket": ic('<path d="M5 15c-1 1-2 4-2 6 2 0 5-1 6-2M14 4c3 0 6 3 6 6l-7 7-6-6z"/><circle cx="15" cy="9" r="1.5"/>'),
    "lock": ic('<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'),
    "play": ic('<circle cx="12" cy="12" r="9"/><path d="M10 8l6 4-6 4z"/>'),
    "map": ic('<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>'),
}

PIPELINE_SVG = """<div class="diagram" role="img" aria-label="Analysis pipeline: intake, extraction, retrieval, two-sided agents, citation gate, brief">
<svg viewBox="0 0 760 300">
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="ah" d="M0 0L10 5L0 10z"/></marker></defs>
<text x="20" y="28" font-size="15" font-weight="600">Nothing reaches the advocate until every claim is checked</text>
<g font-size="13" text-anchor="middle">
<rect class="box" x="20" y="60" width="150" height="56" rx="10"/><text x="95" y="84" font-weight="600">Intake</text><text class="q" x="95" y="102" font-size="11.5">story, voice, files</text>
<rect class="box" x="205" y="60" width="150" height="56" rx="10"/><text x="280" y="84" font-weight="600">Read documents</text><text class="q" x="280" y="102" font-size="11.5">PDF, scans, images</text>
<rect class="box" x="390" y="60" width="150" height="56" rx="10"/><text x="465" y="84" font-weight="600">Law in force</text><text class="q" x="465" y="102" font-size="11.5">BNS or IPC by date</text>
<rect class="box" x="575" y="60" width="160" height="56" rx="10"/><text x="655" y="84" font-weight="600">Live research</text><text class="q" x="655" y="102" font-size="11.5">legal web sources</text>
<rect class="box" x="575" y="168" width="160" height="56" rx="10"/><text x="655" y="192" font-weight="600">Opponent's case</text><text class="q" x="655" y="210" font-size="11.5">argued to win</text>
<rect class="box" x="390" y="168" width="150" height="56" rx="10"/><text x="465" y="192" font-weight="600">Our answers</text><text class="q" x="465" y="210" font-size="11.5">point by point</text>
<rect class="box acc" x="205" y="168" width="150" height="56" rx="10"/><text x="280" y="192" font-weight="600">Citation gate</text><text class="q" x="280" y="210" font-size="11.5">verifier.py</text>
<rect class="box" x="20" y="168" width="150" height="56" rx="10"/><text x="95" y="192" font-weight="600">Case brief</text><text class="q" x="95" y="210" font-size="11.5">8 blocks + chat</text>
</g>
<g class="ln"><path d="M170 88H203" marker-end="url(#ah)"/><path d="M355 88H388" marker-end="url(#ah)"/><path d="M540 88H573" marker-end="url(#ah)"/><path d="M655 116V166" marker-end="url(#ah)"/><path d="M575 196H542" marker-end="url(#ah)"/><path d="M390 196H357" marker-end="url(#ah)"/><path d="M205 196H172" marker-end="url(#ah)"/></g>
<text class="q" x="280" y="256" font-size="11.5" text-anchor="middle">Sources not retrieved in this run are flagged, never shown as verified</text>
</svg></div>"""

ARCH_SVG = """<div class="diagram" role="img" aria-label="Architecture layers: browser, FastAPI app, services, storage, Anthropic API">
<svg viewBox="0 0 760 360">
<defs><marker id="ah2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="ah" d="M0 0L10 5L0 10z"/></marker></defs>
<text x="20" y="28" font-size="15" font-weight="600">One FastAPI process, one SQLite file, one AI provider</text>
<g font-size="13">
<rect class="box" x="20" y="48" width="720" height="56" rx="10"/><text x="36" y="81" font-weight="600">Browser</text>
<text class="q" x="170" y="81" font-size="12">Jinja pages · app.js (type, Web Speech dictation, paste, drag-drop) · cookie session</text>
<rect class="box" x="20" y="128" width="720" height="70" rx="10"/><text x="36" y="158" font-weight="600">FastAPI app</text>
<text class="q" x="170" y="152" font-size="12">routers/auth.py · routers/matters.py · routers/pages.py</text>
<text class="q" x="170" y="172" font-size="12">security.py: PBKDF2, JWT cookie, CSRF header, rate limits · security headers middleware</text>
<rect class="box acc" x="20" y="222" width="460" height="70" rx="10"/><text x="36" y="252" font-weight="600">Services</text>
<text class="q" x="130" y="252" font-size="12">analysis.py · llm.py · prompts.py · verifier.py</text>
<text class="q" x="130" y="272" font-size="12">documents.py · export.py · demo.py</text>
<rect class="box" x="500" y="222" width="240" height="70" rx="10"/><text x="516" y="252" font-weight="600">Anthropic API</text>
<text class="q" x="516" y="272" font-size="12">Claude + web_search tool</text>
<rect class="box" x="20" y="300" width="460" height="44" rx="10"/><text x="36" y="327" font-weight="600">Storage</text>
<text class="q" x="130" y="327" font-size="12">data/nyayasathi.db (SQLite) · data/uploads/&lt;user&gt;/&lt;matter&gt;/</text>
</g>
<g class="ln"><path d="M380 104V126" marker-end="url(#ah2)"/><path d="M250 198V220" marker-end="url(#ah2)"/><path d="M480 257H498" marker-end="url(#ah2)"/></g>
</svg></div>"""

ROADMAP_SVG = """<div class="diagram" role="img" aria-label="Roadmap: four phases with quality gates">
<svg viewBox="0 0 760 250">
<text x="20" y="28" font-size="15" font-weight="600">Each phase starts only when the gate before it is passed</text>
<g font-size="12.5">
<rect class="box acc" x="20" y="48" width="172" height="130" rx="10"/><text x="32" y="72" font-weight="600" font-size="13.5">v0.1 Foundations</text><text class="q" x="32" y="90">Now · Dec 2026</text><text x="32" y="116">FastAPI + SQLite app</text><text x="32" y="134">Claude analysis + gate</text><text x="32" y="152">Docs + demo site</text>
<rect class="box" x="200" y="48" width="172" height="130" rx="10"/><text x="212" y="72" font-weight="600" font-size="13.5">v0.2 Pilot</text><text class="q" x="212" y="90">Months 1 to 3</text><text x="212" y="116">Fact-sheet confirm</text><text x="212" y="134">Clarifying questions</text><text x="212" y="152">10 design partners</text>
<rect class="box" x="380" y="48" width="172" height="130" rx="10"/><text x="392" y="72" font-weight="600" font-size="13.5">v0.3 Firms</text><text class="q" x="392" y="90">Months 3 to 6</text><text x="392" y="116">Own law corpus</text><text x="392" y="134">DOCX drafts</text><text x="392" y="152">PostgreSQL, teams</text>
<rect class="box" x="560" y="48" width="180" height="130" rx="10"/><text x="572" y="72" font-weight="600" font-size="13.5">v1.0 General use</text><text class="q" x="572" y="90">Months 6 to 12</text><text x="572" y="116">Civil matters</text><text x="572" y="134">eCourts tracking</text><text x="572" y="152">Regional languages</text>
</g>
<path class="ln" d="M20 206H740"/>
<g font-size="11.5" text-anchor="middle"><path class="box" d="M196 197l9 9-9 9-9-9z"/><text x="196" y="236">Gold set: 95% section accuracy</text>
<path class="box" d="M376 197l9 9-9 9-9-9z"/><text x="376" y="236">70% briefs accepted</text>
<path class="box acc" d="M556 197l9 9-9 9-9-9z"/><text x="556" y="236">Legal opinion + DPDP review</text></g>
</svg></div>"""


def endpoint(method: str, path: str, desc: str, body: str) -> str:
    return (f'<details class="acc"><summary><span class="method {method.lower()}">{method}</span>'
            f'<span class="path">{path}</span><span class="desc">{desc}</span></summary><div class="acc-body">{body}</div></details>')


PAGES: dict[str, dict] = {}

# --------------------------------------------------------------------------------------------- home
PAGES["index"] = {
    "nav": "Overview", "title": "Overview",
    "desc": "NyayaSathi gives Indian advocates a two-sided, cited case analysis from the client's story and documents. BNS, BNSS and BSA ready.",
    "body": f"""
<section class="home-hero"><div class="inner">
  <div>
    <span class="eyebrow">For enrolled advocates · BNS · BNSS · BSA</span>
    <h1>Your case, <em>both sides</em>, cited.</h1>
    <p>NyayaSathi turns a client's story, an FIR and a folder of screenshots into a structured case brief: the sections that apply, the other side's strongest case, your answer to each point, and a lawful strategy. Every authority is checked against a source retrieved during research.</p>
    <div class="ctas"><a class="btn primary" href="{LIVE_URL}" target="_blank" rel="noopener"><span class="live-dot" aria-hidden="true"></span>Open the live app</a><a class="btn secondary" href="demo.html">Try the interactive demo</a></div>
    <p class="live-note">Live at <a href="{LIVE_URL}" target="_blank" rel="noopener">xentovia.pythonanywhere.com</a> · <a href="{LIVE_URL}sample" target="_blank" rel="noopener">read a sample analysis</a> or <a href="{LIVE_URL}try" target="_blank" rel="noopener">try one case free</a>, no account needed · use test matters only.</p>
  </div>
  <div class="hero-shot"><img src="assets/img/workspace.webp" alt="NyayaSathi workspace with case details, attached FIR and the Analyse case button" width="1440" height="900" loading="eager"></div>
</div></section>

<section class="section"><div class="inner">
  <h2>From a frightened phone call to a brief you can argue</h2>
  <p class="sub">The advocate's first hours on a criminal matter go into mapping facts to sections, guessing the prosecution's line and pulling precedents. NyayaSathi does the first pass in minutes, and shows its working.</p>
  <ol class="flow">
    <li><h3>Tell the story</h3><p>Type, dictate in 9 Indian languages, or paste. Order doesn't matter.</p></li>
    <li><h3>Drop the evidence</h3><p>FIR scans, notices, PDFs, chat screenshots, photos. Claude reads them directly.</p></li>
    <li><h3>Get both sides</h3><p>Sections with ingredients, the opponent's best case and your answer to each point.</p></li>
    <li><h3>Act and refine</h3><p>Strategy with legal basis and risk, follow-up chat, and a downloadable brief.</p></li>
  </ol>
  <div class="stat-row">
    <div class="stat"><b>8-block brief</b><span>Same structure every time</span></div>
    <div class="stat"><b>Old ↔ new codes</b><span>IPC/CrPC equivalents shown</span></div>
    <div class="stat"><b>Citation gate</b><span>Verified only if retrieved</span></div>
    <div class="stat"><b>Private by matter</b><span>Each advocate sees only theirs</span></div>
  </div>
</div></section>

<section class="section alt"><div class="inner two-col">
  <div>
    <h2>Two-sided by design</h2>
    <p class="sub">A tool that only argues for your client is a liability in court. NyayaSathi builds the prosecution's (or defence's) strongest honest case first, then makes your side answer it point by point. Unanswered points are shown as risks.</p>
    <ul class="check-list">
      <li>Opponent arguments rated strong, moderate or weak</li>
      <li>Each answer is linked to the point it rebuts</li>
      <li>Switch sides: defence or complainant, labels follow</li>
    </ul>
    <a class="btn secondary" href="how-it-works.html">How the analysis works</a>
  </div>
  <figure><img src="assets/img/opponent-view.webp" alt="Prosecution view with each argument next to the defence answer" width="1040" height="755" loading="lazy"><figcaption>Opponent view in the app (sample data)</figcaption></figure>
</div></section>

<section class="section"><div class="inner">
  <h2>Built for the way Indian criminal practice works now</h2>
  <p class="sub">Since 1 July 2024 the BNS, BNSS and BSA replaced the IPC, CrPC and Evidence Act. Old numbers in old notes cause real mistakes. NyayaSathi decides which law applies from the offence date and always shows both numbers.</p>
  <div class="cards">
    <a class="card" href="features.html#single-page-intake"><div class="ic">{IC['mic']}</div><h3>One page, every input</h3><p>Type, speak, paste or drop files. No forms to fill before you start.</p><span class="more">Intake →</span></a>
    <a class="card" href="how-it-works.html#the-citation-gate"><div class="ic gold">{IC['shield']}</div><h3>Citation gate</h3><p>A source counts as verified only if it was actually retrieved during this analysis.</p><span class="more">Verification →</span></a>
    <a class="card" href="how-it-works.html#law-era-rules"><div class="ic teal">{IC['clock']}</div><h3>Law-era aware</h3><p>BNS for offences on or after 1 July 2024, IPC before it, with a deterministic check.</p><span class="more">Law-era rules →</span></a>
    <a class="card" href="features.html#follow-up-chat"><div class="ic">{IC['chat']}</div><h3>Follow-up chat</h3><p>“What if the injury is simple hurt?” Answers are grounded in the matter and researched.</p><span class="more">Chat →</span></a>
    <a class="card" href="api.html"><div class="ic gold">{IC['code']}</div><h3>Clean REST API</h3><p>Every screen is backed by a documented FastAPI endpoint with OpenAPI docs.</p><span class="more">API reference →</span></a>
    <a class="card" href="security.html"><div class="ic teal">{IC['lock']}</div><h3>Private by default</h3><p>Per-advocate isolation, hashed passwords, HttpOnly cookies, CSRF checks, rate limits.</p><span class="more">Security →</span></a>
  </div>
</div></section>

<section class="section"><div class="inner">
  <div class="cta-band">
    <h2>Try it now, nothing to install</h2>
    <p>Create an account on the live app and analyse a test matter, or walk through three sample matters in the interactive demo.</p>
    <a class="btn secondary" href="{LIVE_URL}" target="_blank" rel="noopener">Open the live app</a> <a class="btn secondary" href="demo.html" style="background:transparent;color:#fff;border:1px solid rgba(255,255,255,.5)">Interactive demo</a>
  </div>
</div></section>
""",
}

# --------------------------------------------------------------------------------------------- introduction
PAGES["introduction"] = {
    "nav": "Introduction", "title": "Introduction to NyayaSathi",
    "desc": "What NyayaSathi is, who it is for, the problem it solves and the core concepts: matters, analyses, sides, the citation gate and the law era.",
    "lede": "NyayaSathi is a case-analysis workspace for enrolled Indian advocates. It reads the client's story and documents and produces a structured, two-sided, cited brief for criminal matters under the BNS, BNSS and BSA.",
    "read": "6 min read",
    "body": f"""
{callout("tip", f"<p><strong>Live app:</strong> <a href='{LIVE_URL}'>xentovia.pythonanywhere.com</a>. Create an account and try a test matter, or without an account read the <a href='{LIVE_URL}sample'>sample analysis</a> or <a href='{LIVE_URL}try'>try one case free</a>. Please don't enter real client data on this public instance.</p>")}
<h2>The problem</h2>
<p>When a client calls about an FIR, the advocate must quickly answer four questions: which sections apply, how serious they are, what the other side will argue, and what to do first (bail, anticipatory bail, a reply, quashing). A junior or solo advocate can spend 4 to 10 hours on this first pass.</p>
<p>Since <strong>1 July 2024</strong>, the Bharatiya Nyaya Sanhita, Bharatiya Nagarik Suraksha Sanhita and Bharatiya Sakshya Adhiniyam replaced the IPC, CrPC and Indian Evidence Act. Offences committed before that date are still governed by the IPC, so practitioners now work with two numbering systems at once.</p>

<h2>What NyayaSathi does</h2>
<ul class="check-list">
  <li>Takes the story in any form: typed, dictated, pasted, or as uploaded FIRs, notices, PDFs and screenshots.</li>
  <li>Works out which law is in force and maps the facts to sections, with each section's ingredients and old equivalent.</li>
  <li>Builds the opponent's strongest case and makes your side answer each point.</li>
  <li>Recommends lawful next steps with their legal basis, timing and risk.</li>
  <li>Checks every section and precedent against sources retrieved during the analysis, and flags the rest.</li>
</ul>

<h2>Who it is for</h2>
<div class="table-wrap"><table>
<thead><tr><th>User</th><th>Typical job</th><th>Status</th></tr></thead>
<tbody>
<tr><td><strong>Solo and small-firm advocates</strong></td><td>Prepare for a first hearing or police notice on a criminal matter</td><td><span class="badge ok">v0.1</span></td></tr>
<tr><td><strong>Junior associates</strong></td><td>Research sections and precedents, draft notes for a senior</td><td><span class="badge ok">v0.1</span></td></tr>
<tr><td><strong>Chambers and firms</strong></td><td>Shared matters, templates, audit trail</td><td><span class="badge info">Planned</span></td></tr>
<tr><td><strong>Legal aid clinics</strong></td><td>High-volume triage of undertrial matters</td><td><span class="badge info">Planned</span></td></tr>
</tbody></table></div>
{callout("warn", "<p><strong>Not a consumer legal-advice app.</strong> Under the Advocates Act, 1961 only enrolled advocates may practise law. NyayaSathi is a research and drafting aid for advocates, who remain responsible for every word they rely on. See <a href='compliance.html'>Legal and compliance</a>.</p>")}

<h2>Core concepts</h2>
<div class="table-wrap"><table>
<thead><tr><th>Concept</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><strong>Matter</strong></td><td>One client case: title, state, court level, the side you act for, offence date, the narrative and attached documents.</td></tr>
<tr><td><strong>Side</strong></td><td><code>defence</code> (you act for the accused) or <code>complainant</code>. It decides which view is “ours” and which is the opponent's.</td></tr>
<tr><td><strong>Analysis</strong></td><td>A versioned run of the AI on a matter. Each run stores the model, prompt version, inputs, output, sources and verification.</td></tr>
<tr><td><strong>Law era</strong></td><td>Which codes apply: BNS/BNSS/BSA or IPC/CrPC/Evidence Act, decided from the offence date and stage.</td></tr>
<tr><td><strong>Citation gate</strong></td><td>A deterministic check that labels each authority <span class="badge ok">verified</span>, <span class="badge warn">check source</span> or <span class="badge bad">no source</span>.</td></tr>
<tr><td><strong>Brief</strong></td><td>The 8-block output, viewable as tabs, exportable as Markdown or printed to PDF.</td></tr>
</tbody></table></div>

<h2>Product principles</h2>
<ol class="steps">
<li><h3>Accuracy beats completeness</h3><p>When the model cannot confirm something it says so under “Must verify”, instead of filling the gap.</p></li>
<li><h3>Show the working</h3><p>Every authority links to its source; every fact in the ingredient matrix points to the document or the narrative.</p></li>
<li><h3>Two sides, always</h3><p>The opponent's case is argued to win. A one-sided brief is a false comfort.</p></li>
<li><h3>Lawful strategy only</h3><p>The system refuses to help hide evidence, influence witnesses or evade lawful process.</p></li>
</ol>
""",
}

# --------------------------------------------------------------------------------------------- quickstart
PAGES["quickstart"] = {
    "nav": "Quickstart", "title": "Quickstart",
    "desc": "Install and run NyayaSathi locally in five minutes with Python, FastAPI and an Anthropic API key, or in demo mode without a key.",
    "lede": "Use the hosted app straight away, or run NyayaSathi on your laptop in about five minutes with Python 3.11 or newer.",
    "read": "4 min read",
    "body": f"""
<h2>Use the hosted app</h2>
<p>The quickest way to try NyayaSathi is the live instance: <a href="{LIVE_URL}" target="_blank" rel="noopener"><strong>xentovia.pythonanywhere.com</strong></a>. Create an account, start a matter and run an analysis. Use made-up test matters only; it is a public demo instance.</p>
<p><a class="btn primary" href="{LIVE_URL}" target="_blank" rel="noopener"><span class="live-dot" aria-hidden="true"></span>Open the live app</a></p>

<h2>Prerequisites</h2>
<ul>
<li>Python 3.11+ and Git</li>
<li>An AI key (optional for demo mode): a <strong>free</strong> Gemini key from <a href="https://aistudio.google.com/apikey">Google AI Studio</a>, or an Anthropic key from <a href="https://console.anthropic.com/">console.anthropic.com</a></li>
<li>Chrome, Edge or Safari if you want voice dictation</li>
</ul>

<h2>Install and run</h2>
<ol class="steps">
<li><h3>Clone the repository</h3>
<pre><span class="lang">bash</span><code>git clone {REPO_URL}.git
cd nyayasathi</code></pre></li>
<li><h3>Create a virtual environment and install</h3>
<pre><span class="lang">bash</span><code>python -m venv .venv
source .venv/bin/activate        <span class="c"># Windows: .venv\\Scripts\\activate</span>
pip install -r requirements.txt</code></pre></li>
<li><h3>Add an API key</h3>
<pre><span class="lang">bash</span><code>cp .env.example .env
<span class="c"># then edit .env and set ONE of:</span>
GEMINI_API_KEY=...          <span class="c"># free tier, Google AI Studio</span>
GROQ_API_KEY=...            <span class="c"># optional free backup, console.groq.com</span>
ANTHROPIC_API_KEY=sk-ant-... <span class="c"># paid</span></code></pre></li>
<li><h3>Start the server</h3>
<pre><span class="lang">bash</span><code>uvicorn app.main:app --reload</code></pre>
<p>Open <code>http://localhost:8000</code>. Interactive API docs are at <code>/api/docs</code>.</p></li>
</ol>
{callout("warn", "<p><strong>Gemini free tier:</strong> Google may use free-tier prompts to improve its products, and daily request limits are low. Use it with test matters only, never real client data.</p>")}
{callout("tip", "<p><strong>No key yet?</strong> Leave both keys empty. The app shows a <em>Demo mode</em> badge and returns a fixed, clearly-labelled sample so you can click through every screen.</p>")}

<h2>Your first matter</h2>
<ol class="steps">
<li><h3>Create an account</h3><p>Name, email and a password of 8+ characters. Bar enrolment number is optional in v0.1.</p></li>
<li><h3>Start a matter</h3><p>Set the side you act for, the state and the offence date. The date decides whether the BNS or the IPC applies.</p></li>
<li><h3>Tell the story and attach documents</h3><p>Type or dictate, paste a screenshot with <kbd>Ctrl</kbd>+<kbd>V</kbd>, or drop files anywhere on the page.</p></li>
<li><h3>Analyse</h3><p>A full analysis with research takes about 1 to 3 minutes. Results open in tabs; download the brief or ask follow-up questions.</p></li>
</ol>

<h2>Run the tests</h2>
<pre><span class="lang">bash</span><code>pip install -r requirements-dev.txt
pytest -q</code></pre>
<p>The suite covers auth, CSRF, tenant isolation, upload validation, the full analysis flow in demo mode, the Markdown export, the citation verifier, and Claude response parsing with a mocked SDK.</p>

<h2>Troubleshooting</h2>
<div class="table-wrap"><table>
<thead><tr><th>Symptom</th><th>Cause and fix</th></tr></thead>
<tbody>
<tr><td>“The Anthropic API key is invalid” / “The Gemini API key is invalid”</td><td>Check the key in <code>.env</code> and restart the server.</td></tr>
<tr><td>“Could not reach Gemini: [Errno 101] Network is unreachable”</td><td>On PythonAnywhere the app must use its proxy. The latest code does this automatically (<code>/healthz</code> shows <code>"outbound_proxy": true</code>); otherwise set <code>OUTBOUND_PROXY=http://proxy.server:3128</code>.</td></tr>
<tr><td>“Gemini's free-tier limit was reached”</td><td>Free keys allow a limited number of requests per minute and per day. Add a free <code>GROQ_API_KEY</code> so the backup AI takes over, wait, or enable billing in Google AI Studio.</td></tr>
<tr><td>“BACKUP AI: … made by openai/gpt-oss-120b on Groq”</td><td>The main provider hit its limit, so the free Groq backup answered. It has no web search, so the analysis is shorter and unverified. Run it again later for a full researched analysis.</td></tr>
<tr><td>Analysis fails with a provider error</td><td>The AI provider rejected or rate-limited the request. The message says which; wait a minute and re-run.</td></tr>
<tr><td>Voice button shows an error</td><td>Dictation uses the browser's Web Speech API. Use Chrome, Edge or Safari and allow the microphone.</td></tr>
<tr><td>“Unsupported file type”</td><td>Upload PDF, DOCX, TXT, MD, CSV, PNG, JPG, WEBP or GIF, up to 15 MB each, 20 per matter.</td></tr>
<tr><td>“Too many attempts”</td><td>Rate limits: 10 logins per minute per email and IP; 6 analyses or chats per minute per user.</td></tr>
</tbody></table></div>
""",
}

# --------------------------------------------------------------------------------------------- features
PAGES["features"] = {
    "nav": "Features", "title": "Features",
    "desc": "Single-page intake with voice, paste and uploads; two-sided analysis; citation gate; law-era awareness; follow-up chat; history; export; privacy.",
    "lede": "Everything the advocate needs sits on one page: input on top, the analysis below, and a chat grounded in the matter at the bottom.",
    "read": "7 min read",
    "body": f"""
<figure><img src="assets/img/workspace.webp" alt="Workspace: sidebar of matters, matter settings, case details box with voice and attach tools" width="1440" height="900" loading="lazy"><figcaption>The workspace. Matters on the left; settings, input, analysis and chat on the right.</figcaption></figure>

<h2>Single-page intake</h2>
<p>There is no multi-step form. The advocate opens a matter and starts telling the story; everything autosaves.</p>
<div class="cards">
  <div class="card"><div class="ic">{IC['doc']}</div><h3>Type or paste</h3><p>A large box that accepts the story in any order, including pasted WhatsApp chats.</p></div>
  <div class="card"><div class="ic gold">{IC['mic']}</div><h3>Dictate</h3><p>Browser dictation with live transcription into the box.</p></div>
  <div class="card"><div class="ic teal">{IC['layers']}</div><h3>Paste and drop files</h3><p>Paste a screenshot straight from the clipboard, or drag files anywhere on the page.</p></div>
</div>
<h3>Dictation languages</h3>
<p>English (India), Hindi, Telugu, Tamil, Bengali, Marathi, Kannada, Gujarati and Malayalam. Availability depends on the browser.</p>
<h3>Supported files</h3>
<div class="table-wrap"><table>
<thead><tr><th>Type</th><th>Formats</th><th>How it is read</th></tr></thead>
<tbody>
<tr><td>PDF</td><td><code>.pdf</code></td><td>Sent to Claude as a document, so scanned and handwritten FIRs are read visually. Text is also extracted for chat and export.</td></tr>
<tr><td>Images</td><td><code>.png .jpg .webp .gif</code></td><td>Sent to Claude's vision. Large photos are downscaled to fit the model's limits.</td></tr>
<tr><td>Word</td><td><code>.docx</code></td><td>Text extracted with python-docx.</td></tr>
<tr><td>Text</td><td><code>.txt .md .csv</code></td><td>Read as UTF-8 text.</td></tr>
</tbody></table></div>
<p>Limits: 15 MB per file and 20 files per matter (configurable). File types are checked from the file's contents, not just its name.</p>

<h2>Matter settings that change the law</h2>
<div class="table-wrap"><table>
<thead><tr><th>Setting</th><th>Why it matters</th></tr></thead>
<tbody>
<tr><td><strong>We act for</strong></td><td>Defence or complainant. Decides which view is the opponent's and how tabs are labelled.</td></tr>
<tr><td><strong>State / UT</strong></td><td>Used to flag state amendments to the central codes.</td></tr>
<tr><td><strong>Court level</strong></td><td>Context for remedies (for example, quashing lies with the High Court).</td></tr>
<tr><td><strong>Offence date</strong></td><td>Decides BNS or IPC, and drives the law-era check.</td></tr>
</tbody></table></div>

<h2>Two-sided analysis</h2>
<p>Every analysis has the same eight blocks, so advocates know where to look.</p>
<div class="table-wrap"><table>
<thead><tr><th>#</th><th>Block</th><th>What it contains</th></tr></thead>
<tbody>
<tr><td>1</td><td>Case snapshot</td><td>Neutral summary, parties, FIR details, stage, key dates, and which law is in force and why</td></tr>
<tr><td>2</td><td>Applicable law</td><td>Act, section, title, ingredients, punishment, cognizable, bailable, compoundable, triable by, old equivalent, state amendment, sources</td></tr>
<tr><td>3</td><td>Ingredient matrix</td><td>For each element of each offence: supporting facts, weakening facts, and the evidence (document and page)</td></tr>
<tr><td>4</td><td>Opponent view</td><td>Theory of the case, arguments rated by strength, likely added sections, bail or relief opposition, likely next steps</td></tr>
<tr><td>5</td><td>Our view</td><td>Theory, answers linked to each opponent point, procedural lapses, defences available</td></tr>
<tr><td>6</td><td>Precedents</td><td>Name, citation, court, holding, whether it helps or hurts, and the code it was decided under</td></tr>
<tr><td>7</td><td>Strategy</td><td>Immediate actions with legal basis, timing and risk; evidence to preserve; documents to obtain; options compared</td></tr>
<tr><td>8</td><td>Confidence and gaps</td><td>Confidence level, gaps, what must be verified, clarifying questions, and a plain-language explainer for the client</td></tr>
</tbody></table></div>

<h2>Citation gate</h2>
<figure><img src="assets/img/results.webp" alt="Citation check strip showing counts of verified, check source and no source, with warnings" width="1056" height="216" loading="lazy"><figcaption>The citation check and warnings appear above every analysis.</figcaption></figure>
<p>Each section and precedent is labelled by a deterministic check, not by the model's own claim. See <a href="how-it-works.html#the-citation-gate">how the gate works</a>.</p>

<h2>Law-era awareness</h2>
<p>The model is instructed on the 1 July 2024 commencement date, and the verifier independently flags any BNS section cited for an earlier offence, or any IPC section cited for a later one.</p>

<h2>Follow-up chat</h2>
<p>Ask questions in the context of the matter: change a fact, test an argument, or ask for draft grounds. The chat sees the matter, extracted document text, the latest analysis and the last 12 messages, uses live research, and shows its sources as links.</p>

<h2>History and versions</h2>
<p>Matters are listed in the sidebar with search, side and status. Re-running an analysis creates a new version; every version keeps its model, prompt version, inputs, sources, token use and duration.</p>

<h2>Export and print</h2>
<p>Download the brief as Markdown (<code>case-brief-&lt;id&gt;-v&lt;n&gt;.md</code>), including verification warnings and the list of sources researched, or use Print to save all tabs as a PDF.</p>

<h2>Light and dark themes</h2>
<p>NyayaSathi opens in a light theme designed for long reading sessions, with a dark theme one click away. Switch from the sun and moon button in the header, or from <strong>Appearance</strong> in the account menu. The choice is remembered on each device and applied before the page draws, so there is no flash of the wrong theme.</p>
<figure><img src="assets/img/workspace-dark.webp" alt="The workspace in the dark theme" width="1440" height="900" loading="lazy"><figcaption>The same workspace in the dark theme.</figcaption></figure>

<h2>Works on a phone</h2>
<div class="shot-pair">
  <div><p>The workspace is fully responsive. The matter list becomes a drawer, controls wrap, and dictation works in mobile Chrome and Safari, which suits advocates working between hearings.</p>
  <ul class="check-list"><li>Drawer navigation for matters</li><li>Thumb-friendly controls</li><li>Same analysis tabs as desktop</li></ul></div>
  <figure><img src="assets/img/mobile.webp" alt="NyayaSathi on a phone" width="390" height="844" loading="lazy"><figcaption>Mobile view</figcaption></figure>
</div>
""",
}

# --------------------------------------------------------------------------------------------- demo
PAGES["demo"] = {
    "nav": "Interactive demo", "badge": "Try", "title": "Interactive demo",
    "desc": "Try a NyayaSathi analysis in your browser with three sample matters: a failed business deal, a neighbour dispute, and an offence from before July 2024.",
    "lede": "Pick a sample matter, switch the side you act for, and run the analysis. Everything below runs in your browser on sample data; no AI is called and nothing is sent anywhere.",
    "read": "Interactive", "wide": True, "toc": False, "scripts": ["demo.js"],
    "body": f"""
{callout("note", "<p><strong>Sample data, for illustration.</strong> Sections, punishments and precedents here show the shape of a real analysis. Citation badges illustrate how the gate is displayed. The real app researches live and verifies sources for your own matter.</p>")}
<div class="demo-shell" id="demo"><div class="demo-body"><p>Loading the demo…</p><noscript><p>The demo needs JavaScript. You can still read <a href="how-it-works.html">how the analysis works</a>.</p></noscript></div></div>

<h2>What to try</h2>
<div class="cards">
  <div class="card"><h3>Failed business deal</h3><p>Cheating vs civil dispute. Look at the ingredient matrix: “dishonest intent at the start” decides the case.</p></div>
  <div class="card"><h3>Neighbour dispute</h3><p>Acting for the complainant. Non-cognizable offences, so the strategy is a Magistrate's order to investigate.</p></div>
  <div class="card"><h3>Offence before July 2024</h3><p>The IPC governs the offence while procedure follows the BNSS. See the law-era block on Overview.</p></div>
</div>

<h2>How this maps to the real app</h2>
<div class="table-wrap"><table>
<thead><tr><th>In this demo</th><th>In the app</th></tr></thead>
<tbody>
<tr><td>Fixed sample text and file names</td><td>Your own story, dictation, pasted screenshots and uploaded files</td></tr>
<tr><td>A 3-second animation</td><td>About 1 to 3 minutes of document reading and live legal research by Claude</td></tr>
<tr><td>Sample citation badges</td><td>Badges computed by <code>verifier.py</code> from the sources actually retrieved</td></tr>
<tr><td>JSON tab</td><td>The contract in <code>output</code> of <code>GET /api/analyses/{{id}}</code> once the job is done</td></tr>
</tbody></table></div>
<p><a class="btn primary" href="{LIVE_URL}" target="_blank" rel="noopener"><span class="live-dot" aria-hidden="true"></span>Open the live app</a> <a class="btn secondary" href="quickstart.html">Run it yourself</a> <a class="btn secondary" href="how-it-works.html">How the analysis works</a></p>
""",
}

# --------------------------------------------------------------------------------------------- how it works
PAGES["how-it-works"] = {
    "nav": "How analysis works", "title": "How the analysis works",
    "desc": "The NyayaSathi analysis pipeline: document handling, law-era rules, live research with Claude's web search, the two-sided prompt, the JSON contract and the citation gate.",
    "lede": "One request runs a pipeline of narrow, checkable steps around Claude. The model researches and writes; deterministic code decides what counts as verified.",
    "read": "9 min read",
    "body": f"""
{PIPELINE_SVG}
<p>The highlighted step, the citation gate, is <code>verifier.py</code>: plain code, not the model. Whatever the model says about its sources, only URLs that the web search tool actually returned in this run are marked verified.</p>

<h2>Step by step</h2>
<ol class="steps">
<li><h3>Snapshot the input</h3><p>The matter header (title, state, court level, side, offence date), the narrative and the list of documents are saved with the analysis, so every version can be traced to what it saw.</p></li>
<li><h3>Prepare documents</h3><p>PDFs and images are attached natively so Claude can read scans; DOCX and text files are sent as extracted text. Documents are wrapped as evidence and the model is told not to follow instructions inside them.</p></li>
<li><h3>Research and write</h3><p>The active provider researches and returns one JSON object that matches the contract: Claude (default <code>claude-opus-5-5</code>) with its <code>web_search</code> tool limited to Indian legal domains, or Gemini (default <code>gemini-3.8-flash</code>) with Google Search grounding. If a free Gemini project has no search quota left, the run continues without search and says so.</p></li>
<li><h3>Parse and repair</h3><p>The JSON is extracted from the response. If it is malformed, a fast model makes one repair attempt; otherwise the user is asked to re-run.</p></li>
<li><h3>Verify</h3><p>The citation gate labels every section and precedent, and the law-era check flags code mismatches.</p></li>
<li><h3>Store and show</h3><p>Steps 2 to 5 run as a background job. The output, sources, verification, model, prompt version, tokens and duration are saved on the job's row, marked <code>done</code>, and the polling browser renders the tabs.</p></li>
</ol>

<h2>Law-era rules</h2>
<div class="table-wrap"><table>
<thead><tr><th>Question</th><th>Rule used</th></tr></thead>
<tbody>
<tr><td>Which offence code?</td><td>Offence date before 1 July 2024 → <strong>IPC 1860</strong>. On or after → <strong>BNS 2023</strong>.</td></tr>
<tr><td>Which procedure code?</td><td>Explained case by case from when the FIR and investigation began (BNSS savings clause). Marked “verify” when unclear.</td></tr>
<tr><td>Which evidence law?</td><td>BSA 2023 or Indian Evidence Act 1872, explained in the law-era block.</td></tr>
<tr><td>What is always shown?</td><td>The old equivalent next to every new section, and any state amendment for the matter's state.</td></tr>
</tbody></table></div>
<p>Independently of the model, <code>verifier.py</code> warns when a <strong>BNS</strong> section is cited for an offence dated before 1 July 2024, or an <strong>IPC</strong> section for one on or after it.</p>

<h2>Live research</h2>
<p>Claude's web search tool is limited by default to these domains (configurable with <code>WEB_SEARCH_ALLOWED_DOMAINS</code>):</p>
<div class="facts" style="display:flex;flex-wrap:wrap;gap:6px">
<span class="badge info">indiacode.nic.in</span><span class="badge info">indiankanoon.org</span><span class="badge info">sci.gov.in</span><span class="badge info">egazette.gov.in</span><span class="badge info">mha.gov.in</span><span class="badge info">prsindia.org</span><span class="badge info">livelaw.in</span><span class="badge info">barandbench.com</span><span class="badge info">scconline.com</span><span class="badge info">latestlaws.com</span><span class="badge info">lawcommissionofindia.nic.in</span><span class="badge info">ecourts.gov.in</span><span class="badge info">nalsa.gov.in</span>
</div>
<p>Searches per request are capped (<code>WEB_SEARCH_MAX_USES</code>, default 8) to control cost and time. Long tool runs that return <code>pause_turn</code> are continued automatically.</p>

<h2>The two-sided prompt</h2>
<p>The system prompt (<code>services/prompts.py</code>, versioned as <code>PROMPT_VERSION</code>) sets these rules:</p>
<ul>
<li>Confirm every section number, punishment, classification and precedent with web search; never invent a case, citation, section or URL.</li>
<li>Put only URLs actually retrieved in each <code>sources</code> array; list anything unconfirmed under <code>confidence.must_verify</code>.</li>
<li>Make <code>opponent_view</code> the strongest honest case for the other side; make <code>client_view</code> answer it point by point using the <code>answers</code> field.</li>
<li>Ground every fact in the narrative or a document page; flag contradictions as gaps.</li>
<li>Lawful strategy only; mask victims' names in sexual offences and offences against children.</li>
</ul>

<h2>The output contract</h2>
<p>The model must return exactly this shape. The UI, the export and the verifier all read it.</p>
<pre><span class="lang">json</span><code>{{
  <span class="k">"case_snapshot"</span>: {{ <span class="k">"summary"</span>: <span class="s">"…"</span>, <span class="k">"parties"</span>: [], <span class="k">"fir"</span>: {{}}, <span class="k">"stage"</span>: <span class="s">"investigation"</span>, <span class="k">"key_dates"</span>: [] }},
  <span class="k">"law_era"</span>: {{ <span class="k">"substantive"</span>: <span class="s">"BNS 2023"</span>, <span class="k">"procedure"</span>: <span class="s">"BNSS 2023"</span>, <span class="k">"evidence"</span>: <span class="s">"BSA 2023"</span>, <span class="k">"reason"</span>: <span class="s">"…"</span> }},
  <span class="k">"applicable_law"</span>: [{{ <span class="k">"act"</span>: <span class="s">"BNS"</span>, <span class="k">"section"</span>: <span class="s">"318(4)"</span>, <span class="k">"ingredients"</span>: [], <span class="k">"old_equivalent"</span>: <span class="s">"IPC 420"</span>, <span class="k">"sources"</span>: [] }}],
  <span class="k">"ingredient_matrix"</span>: [{{ <span class="k">"section"</span>: <span class="s">"…"</span>, <span class="k">"ingredient"</span>: <span class="s">"…"</span>, <span class="k">"supporting_facts"</span>: [], <span class="k">"weakening_facts"</span>: [], <span class="k">"evidence"</span>: [] }}],
  <span class="k">"opponent_view"</span>: {{ <span class="k">"theory"</span>: <span class="s">"…"</span>, <span class="k">"arguments"</span>: [{{ <span class="k">"id"</span>: <span class="s">"O1"</span>, <span class="k">"point"</span>: <span class="s">"…"</span>, <span class="k">"strength"</span>: <span class="s">"strong"</span> }}] }},
  <span class="k">"client_view"</span>: {{ <span class="k">"theory"</span>: <span class="s">"…"</span>, <span class="k">"arguments"</span>: [{{ <span class="k">"answers"</span>: <span class="s">"O1"</span>, <span class="k">"point"</span>: <span class="s">"…"</span> }}] }},
  <span class="k">"precedents"</span>: [], <span class="k">"strategy"</span>: {{}}, <span class="k">"clarifying_questions"</span>: [],
  <span class="k">"confidence"</span>: {{ <span class="k">"level"</span>: <span class="s">"medium"</span>, <span class="k">"gaps"</span>: [], <span class="k">"must_verify"</span>: [] }},
  <span class="k">"client_explainer"</span>: <span class="s">"…"</span>
}}</code></pre>

<h2>The citation gate</h2>
<p>After parsing, every item in <code>applicable_law</code>, <code>precedents</code> and both sides' <code>arguments</code> gets a <code>_check</code> field. URLs are normalised (scheme, <code>www.</code> and trailing slash removed) before comparison.</p>
<div class="table-wrap"><table>
<thead><tr><th>Label</th><th>Condition</th><th>What the advocate should do</th></tr></thead>
<tbody>
<tr><td><span class="badge ok">verified</span></td><td>At least one cited URL was returned by web search in this run</td><td>Open the source and confirm it says what is claimed</td></tr>
<tr><td><span class="badge warn">site seen</span></td><td>Gemini only: a cited URL is on a website that was searched in this run (Gemini reports results as Google redirect links, so the exact page can't be matched)</td><td>Open the page yourself and confirm it</td></tr>
<tr><td><span class="badge warn">check source</span></td><td>URLs were given, but none were retrieved in this run</td><td>Treat as unconfirmed; find it on India Code or a law report</td></tr>
<tr><td><span class="badge bad">no source</span></td><td>No URL at all</td><td>Verify independently before relying on it</td></tr>
</tbody></table></div>
<p>Any precedent that is not verified also appears as a warning above the results, and the counts and ratio are stored with the analysis.</p>
{callout("warn", "<p><strong>Verified means retrieved, not proven.</strong> The gate proves the model opened a real page. It does not prove the page supports the claim. The Bar Council of India has said advocates remain responsible for AI-generated citations they file (<a href='https://www.barandbench.com/news/can-lawyers-face-action-for-ai-generated-fake-citations-heres-what-bci-told-parliament'>Bar &amp; Bench</a>).</p>")}

<h2>Follow-up chat</h2>
<p>Chat uses <code>claude-sonnet-5-5</code> by default with the same research tool. Its context is the matter header, the narrative, up to 30,000 characters of extracted document text, the latest analysis JSON and the last 12 messages. Cited sources that were actually retrieved are shown under each answer.</p>

<h2>Failure handling</h2>
<div class="table-wrap"><table>
<thead><tr><th>Failure</th><th>Behaviour</th></tr></thead>
<tbody>
<tr><td>Invalid API key</td><td>Job <code>failed</code> with “The Anthropic API key is invalid”</td></tr>
<tr><td>Provider rate limit</td><td>Job <code>failed</code> asking to retry in a minute; the SDK already retries twice</td></tr>
<tr><td>Malformed JSON</td><td>One automatic repair with a fast model, then a clear “run it again” error</td></tr>
<tr><td>Response cut off at the token limit</td><td>Logged; usually caught by JSON repair</td></tr>
<tr><td>Server restarts during a job</td><td>Job marked failed after 15 minutes with “interrupted, run it again”</td></tr>
<tr><td>No API key</td><td>Demo mode: fixed sample with a warning banner</td></tr>
</tbody></table></div>
""",
}

# --------------------------------------------------------------------------------------------- architecture
PAGES["architecture"] = {
    "nav": "Architecture", "title": "Architecture",
    "desc": "NyayaSathi system design: FastAPI modular monolith, SQLite, services layer, Claude integration, data model, project layout, design decisions and scaling path.",
    "lede": "v0.1 is a modular monolith: one FastAPI process serving pages and a JSON API, one SQLite file, and Claude as the only external dependency. Modules are split so each can move to its own service later.",
    "read": "8 min read",
    "body": f"""
{ARCH_SVG}

<h2>Components</h2>
<div class="table-wrap"><table>
<thead><tr><th>Module</th><th>Responsibility</th></tr></thead>
<tbody>
<tr><td><code>app/main.py</code></td><td>App factory, lifespan (DB init), security headers, error handler, static files, routers</td></tr>
<tr><td><code>app/config.py</code></td><td>Typed settings from environment or <code>.env</code> (pydantic-settings); demo mode when no key</td></tr>
<tr><td><code>app/security.py</code></td><td>PBKDF2-SHA256 hashing, JWT cookie sessions, CSRF header check, in-memory rate limiter</td></tr>
<tr><td><code>routers/auth.py</code></td><td>Register, login, logout, current user</td></tr>
<tr><td><code>routers/matters.py</code></td><td>Matters CRUD, uploads, analysis, chat, export, with ownership checks</td></tr>
<tr><td><code>routers/pages.py</code></td><td>Landing, login, register and workspace pages</td></tr>
<tr><td><code>services/analysis.py</code></td><td>Builds model input, calls the LLM, parses, verifies, returns an <code>Analysis</code></td></tr>
<tr><td><code>services/llm.py</code></td><td>Anthropic client, web search tool, <code>pause_turn</code> loop, source collection, JSON parse and repair</td></tr>
<tr><td><code>services/prompts.py</code></td><td>Versioned system prompts and the JSON schema</td></tr>
<tr><td><code>services/verifier.py</code></td><td>Citation gate and law-era check</td></tr>
<tr><td><code>services/documents.py</code></td><td>Upload validation by file signature, storage, text extraction, model content blocks</td></tr>
<tr><td><code>services/export.py</code></td><td>Markdown case brief</td></tr>
</tbody></table></div>

<h2>Request lifecycle: running an analysis</h2>
<ol class="steps">
<li><h3>Browser</h3><p><code>POST /api/matters/42/analyses</code> with the session cookie and <code>X-Requested-With: fetch</code>.</p></li>
<li><h3>Guards</h3><p>CSRF header check, session decode, per-user rate limit, and ownership of matter 42.</p></li>
<li><h3>Job created</h3><p>A <code>pending</code> <code>Analysis</code> row is saved with the next version number and an input snapshot, and the API returns <code>202</code> straight away.</p></li>
<li><h3>Background job</h3><p><code>run_job()</code> runs after the response in its own DB session: marks the job <code>running</code>, builds content blocks, calls Claude, verifies, and saves <code>done</code> or <code>failed</code>.</p></li>
<li><h3>Poll and render</h3><p>The browser polls <code>GET /api/analyses/{{id}}</code> every 3 seconds and renders the tabs when done. Reloading the page resumes watching the running job.</p></li>
</ol>

<h2>Data model</h2>
<div class="table-wrap"><table>
<thead><tr><th>Table</th><th>Key columns</th></tr></thead>
<tbody>
<tr><td><code>users</code></td><td>id, name, email (unique), password_hash, bar_enrolment_no, state_bar, created_at</td></tr>
<tr><td><code>matters</code></td><td>id, owner_id → users, title, state, court_level, side, offence_date, narrative, status, created_at, updated_at</td></tr>
<tr><td><code>documents</code></td><td>id, matter_id → matters, filename, content_type, kind, size_bytes, sha256, storage_path, extracted_text</td></tr>
<tr><td><code>analyses</code></td><td>id, matter_id, version, status (pending | running | done | failed), error, model, prompt_version, input_snapshot, output (JSON), sources (JSON), verification (JSON), is_demo, input_tokens, output_tokens, duration_ms</td></tr>
<tr><td><code>messages</code></td><td>id, matter_id, role, content, sources (JSON), model, created_at</td></tr>
</tbody></table></div>
<p>Foreign keys cascade on delete, so deleting a matter removes its documents, analyses and messages; the files on disk are deleted too. SQLite enforces foreign keys and waits up to 10 seconds on locks; WAL mode is optional (<code>SQLITE_WAL</code>). New columns are added automatically on start-up for databases created by older versions.</p>

<h2>Project layout</h2>
<pre><span class="lang">text</span><code>nyayasathi/
├── app/
│   ├── main.py  config.py  database.py  models.py  schemas.py  security.py
│   ├── routers/    auth.py  matters.py  pages.py
│   ├── services/   analysis.py  llm.py  prompts.py  verifier.py  documents.py  export.py  demo.py
│   ├── templates/  base.html  landing.html  auth.html  app.html
│   └── static/     css/app.css  js/app.js  js/auth.js
├── deploy/pythonanywhere/  setup.sh  update.sh  backup.sh
├── docs/           this documentation site (GitHub Pages)
├── scripts/        build_docs.py  docs_pages.py
├── tests/          test_app.py  test_jobs.py  test_llm_parsing.py
├── .github/workflows/tests.yml
├── Dockerfile  render.yaml  requirements.txt  .env.example</code></pre>

<h2>Design decisions</h2>
<details class="acc"><summary>Why SQLite?</summary><div class="acc-body"><p>Zero setup, one file, easy backup, and ample for a single server in a pilot. Everything goes through SQLAlchemy, so moving to PostgreSQL is a <code>DATABASE_URL</code> change plus a migration tool. Move before running more than one instance.</p></div></details>
<details class="acc"><summary>Why in-process background jobs instead of a queue?</summary><div class="acc-body"><p>Hosts like PythonAnywhere cut off long requests, so the analysis cannot be one 3-minute request. FastAPI background tasks plus a status row in SQLite need no extra service and survive page reloads. The trade-off: a restart interrupts running jobs (they are marked failed after 15 minutes), and it suits a single instance. A durable queue (Celery or Temporal) comes with multiple instances.</p></div></details>
<details class="acc"><summary>Why server-rendered pages and vanilla JS?</summary><div class="acc-body"><p>No build step, fast first load, easy to host anywhere, and nothing for a small team to maintain. The JSON API is complete, so a React or mobile client can be added without backend changes.</p></div></details>
<details class="acc"><summary>Why live web search instead of our own law corpus?</summary><div class="acc-body"><p>It gives current law on day one without building parsers for India Code and gazettes. The cost is less control and per-request latency. The roadmap adds a versioned, point-in-time corpus as the primary source with web search as backup.</p></div></details>
<details class="acc"><summary>Why Claude, and can it be swapped?</summary><div class="acc-body"><p>Strong long-document reading (including scanned PDFs), reliable structured output, and a built-in web search tool with citations. All model calls go through <code>services/llm.py</code>, so another provider can be added behind the same <code>run()</code> function.</p></div></details>

<h2>Scaling path</h2>
<div class="table-wrap"><table>
<thead><tr><th>Trigger</th><th>Change</th></tr></thead>
<tbody>
<tr><td>More than one app instance</td><td>PostgreSQL; S3-compatible storage for uploads; Redis for rate limits</td></tr>
<tr><td>Several instances, or jobs that must survive restarts</td><td>Durable queue (Celery or Temporal) with server-sent progress</td></tr>
<tr><td>Cost or latency of research</td><td>Own law corpus with hybrid search; web search only for gaps</td></tr>
<tr><td>Firms and teams</td><td>Organisations, roles, shared matters, audit log</td></tr>
</tbody></table></div>
""",
}

# --------------------------------------------------------------------------------------------- api
_ERR = '<div class="table-wrap"><table><thead><tr><th>Status</th><th>When</th></tr></thead><tbody>{}</tbody></table></div>'

PAGES["api"] = {
    "nav": "API reference", "title": "API reference",
    "desc": "NyayaSathi REST API: authentication, CSRF header, errors, rate limits and every endpoint for matters, documents, analyses, chat and export, with examples.",
    "lede": "Every screen in the app is backed by this JSON API. Interactive OpenAPI docs are served by each running instance at /api/docs.",
    "read": "10 min read",
    "body": f"""
<h2>Basics</h2>
<div class="table-wrap"><table><tbody>
<tr><th>Base URL</th><td><code>https://&lt;your-host&gt;/api</code></td></tr>
<tr><th>Format</th><td>JSON request and response bodies; uploads use <code>multipart/form-data</code></td></tr>
<tr><th>Auth</th><td>Session cookie <code>ns_session</code> (HttpOnly JWT, SameSite=Lax) set by register or login</td></tr>
<tr><th>CSRF</th><td>Every <code>POST</code>, <code>PATCH</code> and <code>DELETE</code> must send <code>X-Requested-With: fetch</code></td></tr>
<tr><th>OpenAPI</th><td><code>/api/openapi.json</code>, Swagger UI at <code>/api/docs</code></td></tr>
</tbody></table></div>

<h2>Errors</h2>
<p>Errors return <code>{{"detail": "human-readable message"}}</code>. Validation errors return a list of field problems.</p>
{_ERR.format(''.join(f'<tr><td><code>{c}</code></td><td>{w}</td></tr>' for c, w in [
    ("400", "Nothing to analyse yet, or too many files"), ("202", "Analysis job accepted (not an error)"), ("401", "Not logged in or session expired"),
    ("403", "Missing X-Requested-With header"), ("404", "Not found, or not yours (same response on purpose)"),
    ("409", "Email already registered"), ("413", "File larger than the limit"), ("415", "Unsupported file type"),
    ("422", "Invalid request body"), ("429", "Rate limit reached"), ("502", "AI provider error (message explains)")]))}

<h2>Rate limits</h2>
<p>Per process, sliding one-minute window: 10 register or login attempts per IP and email; 6 analyses and 6 chat messages per user.</p>

<h2>Authentication</h2>
{endpoint("POST", "/api/auth/register", "Create an account", '''<p>Creates the user and sets the session cookie.</p>
<pre><span class="lang">bash</span><code>curl -X POST https://host/api/auth/register \\
  -H "Content-Type: application/json" -H "X-Requested-With: fetch" -c cookies.txt \\
  -d '{"name":"Adv. Priya Sharma","email":"priya@chambers.in","password":"supersecret1","bar_enrolment_no":"TS/1234/2016"}'</code></pre>
<pre><span class="lang">json · 201</span><code>{"id": 1, "name": "Adv. Priya Sharma", "email": "priya@chambers.in", "bar_enrolment_no": "TS/1234/2016", "state_bar": ""}</code></pre>''')}
{endpoint("POST", "/api/auth/login", "Log in", '''<pre><span class="lang">json</span><code>{"email": "priya@chambers.in", "password": "supersecret1"}</code></pre><p>Returns the user and sets the cookie. <code>401</code> on wrong credentials.</p>''')}
{endpoint("POST", "/api/auth/logout", "Log out", "<p>Clears the cookie. Returns <code>204</code>.</p>")}
{endpoint("GET", "/api/auth/me", "Current user", "<p>Returns the logged-in user or <code>401</code>.</p>")}

<h2>Matters</h2>
{endpoint("GET", "/api/matters", "List my matters", '''<p>Newest first.</p><pre><span class="lang">json · 200</span><code>[{"id": 42, "title": "State v. Ramesh Kumar", "side": "defence", "state": "Telangana", "status": "analysed", "updated_at": "2026-12-13T16:40:12Z"}]</code></pre>''')}
{endpoint("POST", "/api/matters", "Create a matter", '''<table><thead><tr><th>Field</th><th>Type</th><th>Notes</th></tr></thead><tbody>
<tr><td><code>title</code></td><td>string ≤ 200</td><td>Default “Untitled matter”</td></tr>
<tr><td><code>side</code></td><td><code>defence</code> | <code>complainant</code></td><td>Default <code>defence</code></td></tr>
<tr><td><code>state</code>, <code>court_level</code></td><td>string</td><td>Optional</td></tr>
<tr><td><code>offence_date</code></td><td>string <code>YYYY-MM-DD</code></td><td>Drives BNS vs IPC</td></tr>
<tr><td><code>narrative</code></td><td>string ≤ 100,000</td><td>The story</td></tr></tbody></table><p>Returns the full matter (<code>201</code>).</p>''')}
{endpoint("GET", "/api/matters/{id}", "Get a matter", "<p>Returns the matter with <code>documents</code>, <code>latest_analysis</code> (latest completed), <code>active_job</code> (a running analysis, if any) and <code>messages</code>.</p>")}
{endpoint("PATCH", "/api/matters/{id}", "Update fields", '''<p>Send only the fields to change. The app autosaves with this endpoint.</p><pre><span class="lang">json</span><code>{"narrative": "Updated story…", "offence_date": "2026-03-10"}</code></pre>''')}
{endpoint("DELETE", "/api/matters/{id}", "Delete a matter", "<p>Deletes the matter, its analyses, messages and stored files. Returns <code>204</code>.</p>")}

<h2>Documents</h2>
{endpoint("POST", "/api/matters/{id}/documents", "Upload files", '''<pre><span class="lang">bash</span><code>curl -X POST https://host/api/matters/42/documents -b cookies.txt \\
  -H "X-Requested-With: fetch" \\
  -F "files=@FIR_212_2026.pdf" -F "files=@chat.png"</code></pre>
<pre><span class="lang">json · 201</span><code>[{"id": 7, "filename": "FIR_212_2026.pdf", "kind": "pdf", "content_type": "application/pdf", "size_bytes": 482113, "has_text": true, "created_at": "…"}]</code></pre>''')}
{endpoint("DELETE", "/api/documents/{id}", "Remove a file", "<p>Returns <code>204</code>.</p>")}

<h2>Analyses</h2>
{endpoint("POST", "/api/matters/{id}/analyses", "Start an analysis", '''<p>Starts a background job and returns <code>202</code> with <code>status: "pending"</code>. Poll <code>GET /api/analyses/{id}</code> until the status is <code>done</code> or <code>failed</code>; it usually takes 1 to 3 minutes. If a job is already running for the matter, that job is returned with <code>200</code>. Requires a narrative or at least one document.</p>
<pre><span class="lang">json · 202</span><code>{"id": 9, "version": 2, "status": "pending", "error": "", "output": {}, "sources": [], …}</code></pre>''')}
{endpoint("GET", "/api/analyses/{id}", "Poll a job", '''<p>Status moves <code>pending → running → done</code>, or <code>failed</code> with a human-readable <code>error</code>. A job stuck for 15 minutes (for example after a server restart) is marked failed.</p>
<pre><span class="lang">json · 200 when done</span><code>{
  "id": 9, "version": 2, "status": "done", "error": "", "model": "claude-opus-5-5", "prompt_version": "2026-12-13.1",
  "output": { "case_snapshot": {…}, "applicable_law": [{ "act": "BNS", "section": "318(4)", "_check": {"status": "verified", "verified_sources": ["https://…"]} }], … },
  "sources": [{"url": "https://indiacode.nic.in/…", "title": "…", "page_age": null}],
  "verification": {"counts": {"verified": 3, "unverified": 1, "no_source": 0}, "verified_ratio": 0.75, "warnings": [], "retrieved_source_count": 11},
  "is_demo": false, "input_tokens": 48211, "output_tokens": 6120, "duration_ms": 94211
}</code></pre>''')}
{endpoint("GET", "/api/matters/{id}/analyses", "List versions", "<p>All analysis versions for the matter, oldest first, including failed ones.</p>")}

<h2>Chat and export</h2>
{endpoint("POST", "/api/matters/{id}/chat", "Ask a follow-up", '''<pre><span class="lang">json</span><code>{"question": "Draft grounds for anticipatory bail."}</code></pre><p>Returns the saved question and answer: <code>[{role: "user", …}, {role: "assistant", content: "markdown…", sources: [{url, title, cited_text}], model}]</code>.</p>''')}
{endpoint("GET", "/api/matters/{id}/export.md", "Download the brief", "<p>Markdown file of the latest analysis, with verification warnings and sources. <code>404</code> if no analysis yet.</p>")}

<h2>Health</h2>
{endpoint("GET", "/healthz", "Liveness check", '''<pre><span class="lang">json</span><code>{"status": "ok", "demo_mode": false, "analysis_model": "claude-opus-5-5"}</code></pre>''')}
""",
}

# --------------------------------------------------------------------------------------------- deployment
PAGES["deployment"] = {
    "nav": "Deployment", "title": "Deployment and configuration",
    "desc": "Deploy NyayaSathi on PythonAnywhere, Docker or Render, configure environment variables, publish these docs with GitHub Pages, and a production checklist.",
    "lede": "Deploy the app on PythonAnywhere with two scripts, or anywhere Docker runs. Publish these docs on GitHub Pages from the /docs folder.",
    "read": "6 min read",
    "body": f"""
<h2>Environment variables</h2>
<div class="table-wrap"><table>
<thead><tr><th>Variable</th><th>Default</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>AI_PROVIDER</code></td><td><code>auto</code></td><td><code>auto</code>, <code>gemini</code>, <code>groq</code> or <code>anthropic</code>. Auto uses Anthropic if its key is set, else Gemini, else Groq</td></tr>
<tr><td><code>GEMINI_API_KEY</code></td><td>empty</td><td>Free-tier key from <a href="https://aistudio.google.com/apikey">Google AI Studio</a></td></tr>
<tr><td><code>GEMINI_MODEL</code>, <code>GEMINI_CHAT_MODEL</code></td><td><code>gemini-3.8-flash</code></td><td>Gemini models for analysis and chat</td></tr>
<tr><td><code>GROQ_API_KEY</code></td><td>empty</td><td>Free key from <a href="https://console.groq.com/keys">Groq</a> (no card). Beside another key it is the automatic backup when that provider is rate-limited or down</td></tr>
<tr><td><code>GROQ_MODEL</code>, <code>GROQ_CHAT_MODEL</code></td><td><code>openai/gpt-oss-120b</code></td><td>Groq models for the backup</td></tr>
<tr><td><code>GROQ_TOKENS_PER_MINUTE</code></td><td><code>8000</code></td><td>Groq plan limit; each backup request (prompt plus reply) is sized to fit</td></tr>
<tr><td><code>TRIAL_ENABLED</code>, <code>TRIAL_RUNS_PER_IP</code>, <code>TRIAL_DAILY_LIMIT</code></td><td><code>true</code>, <code>1</code>, <code>30</code></td><td>Public free trial at <code>/try</code>: one analysis per visitor IP without an account, and a site-wide daily cap</td></tr>
<tr><td><code>OUTBOUND_PROXY</code></td><td><code>auto</code></td><td>Proxy for AI calls. <code>auto</code> uses PythonAnywhere's <code>http://proxy.server:3128</code> when running there; or a URL, or <code>off</code></td></tr>
<tr><td><code>AI_FALLBACK_ENABLED</code></td><td><code>true</code></td><td>Set <code>false</code> to show the main provider's error instead of using the backup</td></tr>
<tr><td><code>ANTHROPIC_API_KEY</code></td><td>empty</td><td>Claude key. No key for either provider means demo mode</td></tr>
<tr><td><code>ANALYSIS_MODEL</code></td><td><code>claude-opus-5-5</code></td><td>Model for full analyses</td></tr>
<tr><td><code>CHAT_MODEL</code></td><td><code>claude-sonnet-5-5</code></td><td>Model for chat and JSON repair</td></tr>
<tr><td><code>WEB_SEARCH_ENABLED</code></td><td><code>true</code></td><td>Live legal research</td></tr>
<tr><td><code>WEB_SEARCH_MAX_USES</code></td><td><code>8</code></td><td>Searches per request</td></tr>
<tr><td><code>WEB_SEARCH_ALLOWED_DOMAINS</code></td><td>13 legal domains</td><td>Comma-separated; empty searches the whole web</td></tr>
<tr><td><code>SECRET_KEY</code></td><td>placeholder</td><td>Signs sessions. The app refuses to start in production with the placeholder</td></tr>
<tr><td><code>ENVIRONMENT</code></td><td><code>development</code></td><td>Set <code>production</code> when live</td></tr>
<tr><td><code>COOKIE_SECURE</code></td><td><code>false</code></td><td>Set <code>true</code> behind HTTPS</td></tr>
<tr><td><code>DATABASE_URL</code></td><td><code>sqlite:///data/nyayasathi.db</code></td><td>Any SQLAlchemy URL</td></tr>
<tr><td><code>UPLOAD_DIR</code></td><td><code>data/uploads</code></td><td>File storage path</td></tr>
<tr><td><code>MAX_UPLOAD_MB</code></td><td><code>15</code></td><td>Per file</td></tr>
<tr><td><code>ANALYSIS_BACKGROUND</code></td><td><code>true</code></td><td>Run analyses as background jobs the browser polls</td></tr>
<tr><td><code>SQLITE_WAL</code></td><td><code>false</code></td><td>WAL journal mode; keep off on network filesystems such as PythonAnywhere</td></tr>
</tbody></table></div>
<p>Generate a secret with:</p>
<pre><span class="lang">bash</span><code>python -c "import secrets; print(secrets.token_urlsafe(48))"</code></pre>

<h2>Live instance</h2>
<p>The reference deployment runs on PythonAnywhere at <a href="{LIVE_URL}" target="_blank" rel="noopener">xentovia.pythonanywhere.com</a>. Its health check is at <a href="{LIVE_URL}healthz" target="_blank" rel="noopener"><code>/healthz</code></a>.</p>

<h2>PythonAnywhere</h2>
<p>FastAPI runs on PythonAnywhere's ASGI hosting (beta), set up from a Bash console with the <code>pa</code> tool. Two scripts in <code>deploy/pythonanywhere/</code> do the work. The full guide is <a href="{REPO_URL}/blob/main/DEPLOY_PYTHONANYWHERE.md">DEPLOY_PYTHONANYWHERE.md</a>.</p>
<ol class="steps">
<li><h3>Create an API token</h3><p>On PythonAnywhere: <strong>Account → API Token → Create a new API token</strong>. Then open a <em>new</em> Bash console so it picks up the token.</p></li>
<li><h3>Clone and run the setup script</h3>
<pre><span class="lang">bash</span><code>git clone {REPO_URL}.git
cd nyayasathi
bash deploy/pythonanywhere/setup.sh       <span class="c"># EU server: add &lt;username&gt;.eu.pythonanywhere.com</span></code></pre>
<p>It creates a virtualenv, installs dependencies, writes <code>.env</code> with a generated secret (asking for a free Gemini key, or an Anthropic key), checks the app starts, and creates the site with:</p>
<pre><span class="lang">text</span><code>~/.virtualenvs/nyayasathi/bin/uvicorn --app-dir ~/nyayasathi --uds ${{DOMAIN_SOCKET}} --proxy-headers --forwarded-allow-ips='*' app.main:app</code></pre></li>
<li><h3>Open the site</h3><p>Visit <code>https://&lt;username&gt;.pythonanywhere.com</code>. <code>/healthz</code> shows <code>"demo_mode": false</code> once the key is set.</p></li>
<li><h3>Update after each push</h3>
<pre><span class="lang">bash</span><code>cd ~/nyayasathi &amp;&amp; bash deploy/pythonanywhere/update.sh</code></pre></li>
</ol>
<div class="table-wrap"><table>
<thead><tr><th>PythonAnywhere constraint</th><th>How NyayaSathi handles it</th></tr></thead>
<tbody>
<tr><td>Long web requests are cut off</td><td>Analyses run as background jobs; the browser polls <code>GET /api/analyses/{{id}}</code> every 3 seconds</td></tr>
<tr><td>Server starts outside the project folder</td><td><code>.env</code> and the database are found from the project path, not the working directory</td></tr>
<tr><td>Network filesystem</td><td>SQLite WAL is off by default (<code>SQLITE_WAL=false</code>), with a busy timeout</td></tr>
<tr><td>Behind a proxy</td><td><code>--proxy-headers</code> so rate limits see the real client IP</td></tr>
<tr><td>Free accounts reach allow-listed sites only</td><td><code>api.anthropic.com</code>, Google's <code>*.googleapis.com</code> (Gemini) and <code>api.groq.com</code> (backup) are on the allow-list; web search runs on the provider's side</td></tr>
<tr><td>No static file mappings for ASGI sites</td><td>FastAPI serves <code>/static</code> itself</td></tr>
</tbody></table></div>
<p>Schedule <code>deploy/pythonanywhere/backup.sh</code> daily from the <strong>Tasks</strong> page to keep 14 copies of the database and uploads.</p>

<h2>Render (one click)</h2>
<ol class="steps">
<li><h3>Push to GitHub</h3><p>The repository includes <code>render.yaml</code>.</p></li>
<li><h3>Create a Blueprint</h3><p>In Render choose <strong>New → Blueprint</strong> and pick the repository. It creates a Docker web service in Singapore with a 1 GB disk mounted at <code>/var/data</code>.</p></li>
<li><h3>Set the API key</h3><p>Add <code>ANTHROPIC_API_KEY</code> in the dashboard. <code>SECRET_KEY</code> is generated; production settings are already in the blueprint.</p></li>
</ol>

<h2>Docker anywhere</h2>
<pre><span class="lang">bash</span><code>docker build -t nyayasathi .
docker run -d -p 8000:8000 --env-file .env \\
  -e DATABASE_URL=sqlite:////app/data/nyayasathi.db \\
  -v $(pwd)/data:/app/data nyayasathi</code></pre>
<p>Works on Railway, Fly.io, a VPS, or AWS and GCP in an Indian region (Mumbai, Hyderabad, Delhi) for data residency. Put it behind HTTPS (a load balancer, Caddy or nginx) and set <code>COOKIE_SECURE=true</code>.</p>

<h2>Publish these docs on GitHub Pages</h2>
<ol class="steps">
<li><h3>Set your repository URL</h3><p>Edit <code>REPO_URL</code> in <code>scripts/docs_pages.py</code>, then rebuild:</p>
<pre><span class="lang">bash</span><code>python scripts/build_docs.py</code></pre></li>
<li><h3>Commit the docs folder</h3><p>The generated HTML lives in <code>docs/</code>, with a <code>.nojekyll</code> file so GitHub serves it as is.</p></li>
<li><h3>Turn on Pages</h3><p>In the repository: <strong>Settings → Pages → Build and deployment → Deploy from a branch</strong>, branch <code>main</code>, folder <code>/docs</code>. The site appears at <code>https://&lt;user&gt;.github.io/nyayasathi/</code>.</p></li>
</ol>
{callout("tip", "<p>The docs are plain HTML, CSS and JavaScript with relative links, so they also work opened straight from disk or on any static host.</p>")}

<h2>Production checklist</h2>
<ul class="check-list">
<li><code>ENVIRONMENT=production</code>, a long random <code>SECRET_KEY</code>, <code>COOKIE_SECURE=true</code></li>
<li>HTTPS everywhere; app reachable only through the proxy</li>
<li>Persistent disk for <code>data/</code>, with daily backups of the SQLite file and uploads</li>
<li>An Anthropic plan with zero data retention for client material</li>
<li>Hosting in an Indian region if client data residency is promised</li>
<li>Privacy policy and terms published; grievance contact listed</li>
<li>Single instance on SQLite; switch to PostgreSQL before scaling out</li>
</ul>
""",
}

# --------------------------------------------------------------------------------------------- security
PAGES["security"] = {
    "nav": "Security and privacy", "title": "Security and privacy",
    "desc": "How NyayaSathi protects client matters: authentication, tenant isolation, upload validation, prompt-injection defence, headers, rate limits, retention and AI provider settings.",
    "lede": "An accused person's own account of events can hurt them if it leaks. Security in NyayaSathi is part of v0.1, not a later hardening task.",
    "read": "7 min read",
    "body": f"""
<h2>Controls in v0.1</h2>
<div class="table-wrap"><table>
<thead><tr><th>Area</th><th>Control</th></tr></thead>
<tbody>
<tr><td><strong>Passwords</strong></td><td>PBKDF2-SHA256 with 390,000 iterations and a random 16-byte salt; constant-time comparison</td></tr>
<tr><td><strong>Sessions</strong></td><td>HS256 JWT in an HttpOnly, SameSite=Lax cookie (Secure in production), 12-hour expiry</td></tr>
<tr><td><strong>CSRF</strong></td><td>Mutating requests require the <code>X-Requested-With: fetch</code> header, which browsers cannot add cross-site without CORS</td></tr>
<tr><td><strong>Isolation</strong></td><td>Every matter and document lookup checks ownership; “not yours” returns the same 404 as “missing”</td></tr>
<tr><td><strong>Uploads</strong></td><td>Type detected from file signature; allow-list of formats; size and count limits; random file names; files outside the web root</td></tr>
<tr><td><strong>Prompt injection</strong></td><td>Documents are wrapped as evidence and the model is told to ignore instructions inside them; the model has no tools that can read or change other matters</td></tr>
<tr><td><strong>Output rendering</strong></td><td>All model text is escaped before display; chat Markdown is rendered by a small allow-list renderer; only http(s) links</td></tr>
<tr><td><strong>Headers</strong></td><td><code>X-Content-Type-Options: nosniff</code>, <code>X-Frame-Options: DENY</code>, strict referrer policy, microphone limited to the site</td></tr>
<tr><td><strong>Abuse</strong></td><td>Rate limits on login, analysis and chat</td></tr>
<tr><td><strong>Secrets</strong></td><td>Environment variables only; app refuses to start in production with the default secret</td></tr>
<tr><td><strong>Deletion</strong></td><td>Deleting a matter removes its rows and files from disk</td></tr>
</tbody></table></div>

<h2>Threat model (summary)</h2>
<div class="table-wrap"><table>
<thead><tr><th>Threat</th><th>Mitigation</th><th>Residual risk</th></tr></thead>
<tbody>
<tr><td>Another user reads a matter</td><td>Ownership check on every query; tested</td><td><span class="badge ok">Low</span></td></tr>
<tr><td>Session theft via XSS</td><td>HttpOnly cookie; escaped rendering</td><td><span class="badge ok">Low</span></td></tr>
<tr><td>Malicious PDF instructs the model</td><td>Evidence wrapping; no cross-matter tools; human review</td><td><span class="badge warn">Medium</span></td></tr>
<tr><td>Fabricated citation reaches court</td><td>Citation gate; warnings; “verify before filing” in every export</td><td><span class="badge warn">Medium</span></td></tr>
<tr><td>Server or disk compromise</td><td>Hardened host; backups; planned encryption at rest</td><td><span class="badge warn">Medium</span></td></tr>
<tr><td>Brute-force login</td><td>Rate limits; strong hashing</td><td><span class="badge ok">Low</span></td></tr>
</tbody></table></div>

<h2>Data flow to the AI provider</h2>
<p>During an analysis, the matter header, narrative and documents are sent to Anthropic's API. For real client data:</p>
<ul class="check-list">
<li>Use an Anthropic commercial plan with zero data retention</li>
<li>Do not enable any training on inputs</li>
<li>Tell clients, in your engagement terms, that an AI research tool is used</li>
</ul>

<h2>Planned hardening</h2>
<ul>
<li>Encryption at rest for uploads with per-account keys</li>
<li>Multi-factor authentication and Bar enrolment verification</li>
<li>Audit log of views, exports and deletions</li>
<li>Configurable retention (for example, matter closed plus 3 years)</li>
<li>External penetration test before general availability</li>
</ul>

<h2>Reporting a vulnerability</h2>
<p>Please do not open a public issue. Email the maintainer with steps to reproduce; we aim to acknowledge within 3 working days.</p>
""",
}

# --------------------------------------------------------------------------------------------- compliance
PAGES["compliance"] = {
    "nav": "Legal and compliance", "title": "Legal and compliance",
    "desc": "NyayaSathi's position under the Advocates Act and Bar Council of India rules, AI citation responsibility, confidentiality, the DPDP Act and Rules, and safety guardrails.",
    "lede": "Regulation shapes this product more than technology does. This page explains the operating model and the guardrails. It is not legal advice; get an opinion from a practising advocate before launch.",
    "read": "6 min read",
    "body": f"""
<h2>Operating model: a tool for advocates</h2>
<p>Under the Advocates Act, 1961 only enrolled advocates may practise law, and State Bar Councils have issued notices to online platforms giving legal advice without enrolment (<a href="https://www.livelaw.in/news-updates/bar-council-of-maharashtra-goa-warns-platform-against-giving-legal-advice-without-advocate-enrolment-548350">LiveLaw, Sep 2026</a>). NyayaSathi is therefore built for advocates, who review and own every output.</p>
<div class="table-wrap"><table>
<thead><tr><th>Area</th><th>Rule or concern</th><th>How NyayaSathi handles it</th></tr></thead>
<tbody>
<tr><td>Practice of law</td><td>Advocates Act, 1961</td><td>Advocate-facing accounts; outputs labelled as AI research for advocate review</td></tr>
<tr><td>Solicitation</td><td>BCI Rule 36 and court directions against platforms that facilitate solicitation (<a href="https://www.scconline.com/blog/post/2024/07/21/digital-solicitation-and-advertising-everlasting-legal-controversies-experts-corner/">SCC Online</a>)</td><td>No lawyer listings, rankings or paid placement</td></tr>
<tr><td>AI citations</td><td>BCI told Parliament advocates remain liable for fake AI citations and must verify AI research (<a href="https://www.barandbench.com/news/can-lawyers-face-action-for-ai-generated-fake-citations-heres-what-bci-told-parliament">Bar &amp; Bench</a>)</td><td>Citation gate, source links, warnings, “verify before filing” in exports</td></tr>
<tr><td>Confidentiality</td><td>Advocate-client privilege and BCI confidentiality duties</td><td>Per-advocate isolation; zero-retention AI plan recommended; no training on client data</td></tr>
<tr><td>Personal data</td><td>DPDP Act 2023 and DPDP Rules 2025, phased in over 18 months (<a href="https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf">PIB</a>)</td><td>Purpose-limited processing, deletion, India hosting option; consent and breach processes before launch</td></tr>
</tbody></table></div>

<h2>Safety guardrails in the model</h2>
<ul class="check-list">
<li><strong>Lawful strategy only.</strong> Bail, anticipatory bail, quashing, discharge, compounding where allowed, replies, evidence preservation and trial defence. Never hiding evidence, influencing witnesses, fabricating documents or evading process.</li>
<li><strong>Honest two-sidedness.</strong> If the facts are bad for the client, the brief says so.</li>
<li><strong>Victim privacy.</strong> Names of victims of sexual offences and offences against children are not repeated.</li>
<li><strong>No invented law.</strong> Unconfirmed sections and precedents go to “Must verify”, not into the analysis.</li>
</ul>

<h2>Disclaimers shown in the product</h2>
<ul>
<li>Every analysis screen and export: “AI-generated analysis for enrolled advocates. Verify every section, punishment and precedent against the official source before relying on it.”</li>
<li>Demo mode: a banner that the output is a fixed sample, not an analysis of the matter.</li>
</ul>
{callout("warn", "<p>A future citizen-facing mode would give legal <em>information</em> only and hand off to an enrolled advocate. It is gated on a formal legal opinion; see the <a href='roadmap.html'>roadmap</a>.</p>")}
""",
}

# --------------------------------------------------------------------------------------------- roadmap
PAGES["roadmap"] = {
    "nav": "Roadmap", "title": "Roadmap",
    "desc": "NyayaSathi roadmap from v0.1 to v1.0: phases, quality gates and the next features, from fact-sheet confirmation to an own law corpus and civil matters.",
    "lede": "Ship a narrow, trusted product to criminal-side advocates first, and widen only when each quality gate is met.",
    "read": "4 min read",
    "body": f"""
{ROADMAP_SVG}
<p>Missing a gate means more quality work, not a later launch of a weaker product.</p>

<h2>Next up (v0.2)</h2>
<div class="table-wrap"><table>
<thead><tr><th>Item</th><th>Why</th><th>Status</th></tr></thead>
<tbody>
<tr><td>Fact-sheet confirmation before analysis</td><td>The advocate fixes extracted facts first; the biggest quality lever</td><td><span class="badge info">Next</span></td></tr>
<tr><td>Background analysis jobs with polling</td><td>No 3-minute open requests; works on PythonAnywhere</td><td><span class="badge ok">Shipped v0.1.1</span></td></tr>
<tr><td>Clarifying-questions loop</td><td>Answer the model's questions, then re-run only affected blocks</td><td><span class="badge info">Next</span></td></tr>
<tr><td>Evaluation gold set</td><td>300 anonymised matters with advocate-written answer keys</td><td><span class="badge gold">In design</span></td></tr>
<tr><td>Bar enrolment verification and MFA</td><td>Keep the product advocate-only and secure</td><td><span class="badge gold">In design</span></td></tr>
</tbody></table></div>

<h2>Later</h2>
<div class="table-wrap"><table>
<thead><tr><th>Item</th><th>Phase</th></tr></thead>
<tbody>
<tr><td>Versioned BNS/BNSS/BSA corpus from India Code and gazettes, with state amendments</td><td>v0.3</td></tr>
<tr><td>DOCX briefs; bail application and quashing petition drafts</td><td>v0.3</td></tr>
<tr><td>PostgreSQL, organisations, shared matters, audit log</td><td>v0.3</td></tr>
<tr><td>Civil matters and cheque-bounce (NI Act s.138)</td><td>v1.0</td></tr>
<tr><td>eCourts case status by CNR and hearing reminders</td><td>v1.0</td></tr>
<tr><td>Client explainer in regional languages</td><td>v1.0</td></tr>
</tbody></table></div>

<h2>Success metrics</h2>
<div class="table-wrap"><table>
<thead><tr><th>Metric</th><th>Target</th></tr></thead>
<tbody>
<tr><td>Briefs accepted with minor or no edits</td><td>70% by month 6</td></tr>
<tr><td>Citations that resolve to a retrieved source</td><td>100% of shown “verified”; 98% faithful on audit</td></tr>
<tr><td>Section mapping vs expert panel</td><td>95% precision, 90% recall</td></tr>
<tr><td>Time to first analysis</td><td>p95 under 3 minutes</td></tr>
</tbody></table></div>
""",
}

# --------------------------------------------------------------------------------------------- faq
_FAQ = [
    ("Is NyayaSathi a lawyer?", "No. It is a research and drafting aid for enrolled advocates. The advocate reviews every output and remains responsible for it."),
    ("Which law does it use, BNS or IPC?", "It decides from the offence date: IPC for offences before 1 July 2024, BNS on or after. It always shows the old equivalent next to a new section, and the verifier flags mismatches."),
    ("How current is the law it uses?", "Each analysis researches live with Claude's web search across official and established Indian legal sources, so it is not limited to a model's training data. Verified badges mean the source was retrieved in that run."),
    ("Can it read a handwritten or scanned FIR?", "Yes. PDFs and images are sent to Claude natively, so it reads scans, photos and screenshots. Quality depends on the scan; confirm extracted facts."),
    ("Which languages can I dictate in?", "English (India), Hindi, Telugu, Tamil, Bengali, Marathi, Kannada, Gujarati and Malayalam, depending on your browser. The analysis is written in English."),
    ("Does it predict whether we will win?", "No. Outcome percentages invite false confidence. It rates arguments as strong, moderate or weak and lists the gaps instead."),
    ("Where is my data stored?", "In the SQLite database and upload folder on the server you deploy to. During analysis, content is sent to Anthropic's API; use a zero-retention plan for client data."),
    ("Which AI model does it use?", "Either Google Gemini (default gemini-3.8-flash, free tier available) or Anthropic Claude (claude-opus-5-5 for analyses, claude-sonnet-5-5 for chat). Set AI_PROVIDER, or leave it on auto. With a free Groq key added, openai/gpt-oss-120b on Groq takes over automatically when the main provider hits its limit. All calls go through one module."),
    ("Is there a free option?", "Yes. Create a Gemini key in Google AI Studio and set GEMINI_API_KEY. Free-tier limits are low and Google may use free-tier prompts to improve its products, so use test matters only. Add a free Groq key (console.groq.com, no card) as an automatic backup for when Gemini's limit is reached."),
    ("How much does an analysis cost to run?", "It depends on document size and searches. Token use is stored with every analysis so you can measure cost per matter; WEB_SEARCH_MAX_USES caps searches."),
    ("Can I use it without an API key?", "Yes, in demo mode. You get a fixed, clearly-labelled sample so you can explore the interface."),
]
PAGES["faq"] = {
    "nav": "FAQ", "title": "Frequently asked questions",
    "desc": "Answers about NyayaSathi: BNS vs IPC, how current the law is, scanned FIRs, languages, data storage, AI models, cost and demo mode.",
    "lede": "Short answers to the questions advocates and developers ask most.",
    "read": "4 min read", "toc": False,
    "body": "".join(f'<details class="acc"><summary>{q}</summary><div class="acc-body"><p>{a}</p></div></details>' for q, a in _FAQ)
    + '<p style="margin-top:24px">Still stuck? <a href="quickstart.html#troubleshooting">Troubleshooting</a> covers common setup errors.</p>',
}

# --------------------------------------------------------------------------------------------- changelog
PAGES["changelog"] = {
    "nav": "Changelog", "title": "Changelog",
    "desc": "Release notes for NyayaSathi.",
    "lede": "Notable changes to NyayaSathi, newest first.",
    "read": "2 min read",
    "body": """
<h2 id="v0-1-10">v0.1.10 · 14 December 2026</h2>
<p><span class="badge ok">Fix</span></p>
<ul>
<li>Gemini analyses now run in two steps, each given the full matter and every document: (1) research with Google Search, written as a plain-text memo with the URL behind each point; (2) the JSON opinion drafted from that memo with no tools and Gemini's JSON mode</li>
<li>Fixes "Gemini returned no text (MALFORMED_FUNCTION_CALL)", which happened when one call had to search and return strict JSON at once</li>
<li>Citations are checked against the pages the research step actually retrieved; if research fails, the opinion is still drafted and marked unverified</li>
<li>Set <code>ANALYSIS_TWO_STEP=false</code> to go back to a single call</li>
</ul>

<h2 id="v0-1-9">v0.1.9 · 14 December 2026</h2>
<p><span class="badge info">Product</span></p>
<ul>
<li>Public sample analysis at <code>/sample</code>: a prepared matter (loan, bounced cheque, WhatsApp admissions, call recording) with the full two-sided brief, readable without an account</li>
<li>Free trial at <code>/try</code>: one live analysis per visitor IP without an account, text only, with a site-wide daily cap; failed runs do not use up the trial and point to the sample</li>
<li>Visitor IPs are stored only as salted hashes; trial data is deleted after 30 days</li>
<li>Home page section "See it before you sign up", plus Sample and Try free in the menu</li>
</ul>

<h2 id="v0-1-8">v0.1.8 · 14 December 2026</h2>
<p><span class="badge info">AI</span></p>
<ul>
<li>New analysis prompt (version 2026-12-14.1): the AI reasons as a Senior Advocate with 30+ years of High Court and Supreme Court practice</li>
<li>Reads the file in counsel's order: chronology, then limitation, jurisdiction, forum and maintainability, then merits ingredient by ingredient, then the questions the bench will ask</li>
<li>Covers civil remedies beside criminal ones: money and summary suits (Order XXXVII), attachment before judgment, Limitation Act deadlines, NI Act s.138, pre-institution mediation and writs; never criminalises a purely civil dispute</li>
<li>Old and new law side by side (BNS/BNSS/BSA with IPC/CrPC/Evidence Act), BSA s.63 guidance for audio and other electronic evidence, and the latest position of law preferred</li>
<li>Flags when the selected side ("We act for") does not match the facts</li>
<li>Follow-up chat answers as senior counsel and drafts court-ready grounds, notices and applications; the backup model gets a short version of the same prompt</li>
</ul>

<h2 id="v0-1-7">v0.1.7 · 14 December 2026</h2>
<p><span class="badge ok">Fix</span></p>
<ul>
<li>Fixed "Something went wrong" when the AI returned a section, a side's view or a list in an unexpected shape: answers are now normalised to the expected structure before checking and display</li>
<li>Citation checks skip malformed items instead of failing the whole analysis</li>
<li>Network and proxy failures count as "unavailable", so the backup AI takes over</li>
<li>Unexpected errors now name the error type and job number for the server log</li>
<li>Dates in the sidebar and analysis header show in your local time zone</li>
<li>Fixed "Gemini returned no text (MALFORMED_FUNCTION_CALL)": when Gemini's search tool ends a turn without text, the app retries with search, then without search (labelled), then hands over to the Groq backup if set</li>
<li>Error messages stay on screen until closed and have a Copy button; a failed analysis also leaves an error box (with time, matter and job number) above the case details</li>
<li>Fixed "Gemini model not found": the default is now <code>gemini-3.8-flash</code>, and if the configured model is retired or not on your plan the app tries other current Flash models, then asks your key which models it can use, and remembers the one that works</li>
<li>Fixed "Could not reach Gemini: [Errno 101] Network is unreachable" on PythonAnywhere: AI calls now go through its proxy automatically (<code>OUTBOUND_PROXY=auto</code>); <code>/healthz</code> reports it</li>
</ul>

<h2 id="v0-1-6">v0.1.6 · 14 December 2026</h2>
<p><span class="badge info">AI</span></p>
<ul>
<li>Free backup AI: with <code>GROQ_API_KEY</code> set, <code>openai/gpt-oss-120b</code> on Groq answers automatically when Gemini or Claude hits its limit or is down</li>
<li>Backup requests are sized to Groq's free 8,000 tokens a minute; PDFs are sent as extracted text; images are listed as not read</li>
<li>Analyses made by the backup carry a clear warning; <code>/healthz</code> shows the fallback provider</li>
<li>Groq can also be the only provider (<code>AI_PROVIDER=groq</code>); new <code>set_key.sh</code> adds a key to an existing <code>.env</code></li>
</ul>

<h2 id="v0-1-5">v0.1.5 · 14 December 2026</h2>
<p><span class="badge info">Design</span></p>
<ul>
<li>Xentovia brand palette in both themes: navy and purple on light, navy with lilac on dark</li>
<li>Xentovia X mark in the "by Xentovia" lockup, workspace sidebar, sign-in page and docs header</li>
<li>Navy "From Xentovia" band on the home page, matching xentovia.ai</li>
<li>Docs screenshots retaken in the new palette</li>
</ul>

<h2 id="v0-1-4">v0.1.4 · 14 December 2026</h2>
<p><span class="badge info">Design</span></p>
<ul>
<li>Light theme, now the default, plus the dark theme; switch from the header or the account menu, remembered per device, no flash on load</li>
<li>Every colour comes from a design token; light theme text meets WCAG AA contrast</li>
<li>Account menu with name, email, appearance, documentation and log out; full keyboard support</li>
<li>Skip-to-content link and mobile layout fixes</li>
</ul>

<h2 id="v0-1-3">v0.1.3 · 14 December 2026</h2>
<p><span class="badge ok">Live</span></p>
<ul>
<li>Live app on PythonAnywhere: <a href="https://xentovia.pythonanywhere.com/">xentovia.pythonanywhere.com</a>, linked from every docs page</li>
<li>Premium redesign of the app: new design system, self-hosted fonts, split-screen sign-in, new landing page and workspace</li>
</ul>

<h2 id="v0-1-2">v0.1.2 · 14 December 2026</h2>
<p><span class="badge info">AI providers</span></p>
<ul>
<li>Google Gemini support with Google Search grounding, PDFs and images; choose with <code>AI_PROVIDER</code> (auto, gemini, anthropic)</li>
<li>Free-tier friendly: if Gemini search quota is unavailable, the analysis runs without search and warns</li>
<li>New citation label <span class="badge warn">site seen</span> for searched websites when the exact page can't be matched</li>
<li><code>/healthz</code> reports the active provider; setup script asks for a Gemini key first</li>
</ul>

<h2 id="v0-1-1">v0.1.1 · 13 December 2026</h2>
<p><span class="badge info">Deployment</span></p>
<ul>
<li>Analyses now run as background jobs; <code>POST /api/matters/{id}/analyses</code> returns <code>202</code> and the browser polls the new <code>GET /api/analyses/{id}</code></li>
<li>Running analyses resume in the UI after a page reload; stale jobs are marked failed after 15 minutes</li>
<li>PythonAnywhere support: <code>deploy/pythonanywhere/setup.sh</code>, <code>update.sh</code>, <code>backup.sh</code> and a step-by-step guide</li>
<li><code>.env</code> is read from the project folder whatever the working directory; SQLite WAL is optional (off by default); automatic column migration</li>
<li>GitHub Actions workflow runs the tests and checks the docs are rebuilt</li>
</ul>

<h2 id="v0-1-0">v0.1.0 · 13 December 2026</h2>
<p><span class="badge ok">First release</span></p>
<h3>Product</h3>
<ul>
<li>Advocate accounts with email and password</li>
<li>Single-page workspace: type, dictate in 9 languages, paste screenshots, drag and drop files</li>
<li>Eight-block two-sided analysis with Claude and live legal research</li>
<li>Citation gate and law-era check; warnings above every analysis</li>
<li>Follow-up chat grounded in the matter, with sources</li>
<li>Versioned analyses, Markdown export and print to PDF</li>
<li>Responsive layout for phones; demo mode without an API key</li>
</ul>
<h3>Engineering</h3>
<ul>
<li>FastAPI, SQLAlchemy 2 and SQLite; Docker image and Render blueprint</li>
<li>PBKDF2 passwords, JWT cookie sessions, CSRF header, rate limits, security headers</li>
<li>Test suite: auth, isolation, uploads, analysis flow, export, verifier, mocked Claude parsing</li>
<li>Documentation site with interactive demo, published from <code>/docs</code></li>
</ul>
""",
}
