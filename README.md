# NyayaSathi

**Live app: [xentovia.pythonanywhere.com](https://xentovia.pythonanywhere.com/)** · **Docs: [souravroy0708.github.io/nyayasathi](https://souravroy0708.github.io/nyayasathi/)** · [Interactive demo](https://souravroy0708.github.io/nyayasathi/demo.html)

> The live app is a public demo instance. Use made-up test matters only, never real client data.

A product of **[Xentovia Tech Private Limited](https://xentovia.ai/)**, Agentic AI for Enterprise · [sales@xentovia.ai](mailto:sales@xentovia.ai)

**Two-sided, cited case analysis for Indian advocates.** An advocate tells the client's story (type, dictate, paste) and drops in the FIR, notices, PDFs and screenshots. NyayaSathi uses Google Gemini (free tier) or Anthropic Claude, with live legal research, to produce:

1. Case snapshot and which law applies (BNS/BNSS/BSA or IPC/CrPC/Evidence Act, by offence date)
2. Applicable sections with ingredients, punishment, cognizable/bailable/compoundable, and the old IPC/CrPC equivalent
3. An ingredient-to-fact matrix (facts for and against each element, with evidence)
4. The **opponent's** strongest case (prosecution or defence, depending on your side)
5. **Your side's** answer to each opponent point
6. Precedents that help and hurt
7. Lawful strategy and next steps (bail, anticipatory bail, quashing, evidence to preserve)
8. Confidence, gaps, and clarifying questions, plus a plain-language explainer for the client

Every section and precedent is passed through a **citation gate**: a source counts as *verified* only if Claude's web search actually retrieved it during that run. Anything else is flagged "check source" or "no source".

> This is a tool for enrolled advocates. It does not replace professional judgement. Verify everything before relying on it or filing it.

---

## Tech stack

| Layer | Choice |
| --- | --- |
| Backend + API | Python 3.11+, FastAPI, SQLAlchemy 2 |
| Database | SQLite (single file, no setup) |
| AI | **Google Gemini** (free tier, Google Search grounding) or **Anthropic Claude** (`claude-opus-5-5` / `claude-sonnet-5-5`, web search tool restricted to Indian legal sources). Pick with `AI_PROVIDER` |
| Documents | PDFs and images go to Claude natively (it reads scanned and handwritten FIRs); DOCX/TXT are extracted |
| Frontend | Server-rendered Jinja pages with vanilla JS and CSS (no build step). Voice input uses the browser's Web Speech API (Chrome, Edge, Safari) |
| Auth | Email + password (PBKDF2), JWT in an HttpOnly cookie, CSRF header check, rate limits |

## Run it locally (5 minutes)

```bash
git clone https://github.com/<you>/nyayasathi.git
cd nyayasathi
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then set GEMINI_API_KEY (free) or ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```

Open http://localhost:8000, create an account, start a matter.

- **No API key?** The app runs in **demo mode** and returns a clearly-labelled fixed sample, so you can click through the whole UI.
- **API docs:** http://localhost:8000/api/docs (Swagger UI).
- **Sample analysis:** http://localhost:8000/sample (no login). **Free trial:** http://localhost:8000/try (one case per IP, no login).

Free option: get a Gemini key at https://aistudio.google.com/apikey and set `GEMINI_API_KEY`. Paid option: an Anthropic key from https://console.anthropic.com/. On Gemini's free tier Google may use prompts to improve its products, so use test data only. Optional free backup: a Groq key from https://console.groq.com/keys (no card) as `GROQ_API_KEY`; when Gemini hits its limit, `openai/gpt-oss-120b` on Groq answers instead (no web search, clearly labelled).

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

Covers auth, CSRF, tenant isolation, upload validation, the analysis flow (demo mode), export, the citation verifier, and Claude response parsing (web search results, `pause_turn`) with a mocked SDK.

## Deploy

### PythonAnywhere

Step-by-step guide: **[DEPLOY_PYTHONANYWHERE.md](DEPLOY_PYTHONANYWHERE.md)**. In short, from a PythonAnywhere Bash console:

```bash
git clone https://github.com/<you>/nyayasathi.git && cd nyayasathi
bash deploy/pythonanywhere/setup.sh      # first time
bash deploy/pythonanywhere/update.sh     # after each git push
```

### Render
1. Push this repo to GitHub.
2. On Render: **New > Blueprint**, pick the repo. `render.yaml` sets up a Docker web service with a 1 GB persistent disk for the SQLite file and uploads.
3. Set `ANTHROPIC_API_KEY` in the Render dashboard. `SECRET_KEY` is generated for you.

### Any Docker host (Railway, Fly.io, a VPS, AWS/GCP in an India region)
```bash
docker build -t nyayasathi .
docker run -p 8000:8000 --env-file .env -v $(pwd)/data:/app/data nyayasathi
```
In production set `ENVIRONMENT=production`, a long random `SECRET_KEY`, `COOKIE_SECURE=true` (behind HTTPS), and keep `data/` on a persistent volume.

> SQLite is right for a first version and a single server. Move to PostgreSQL (change `DATABASE_URL`) before running several instances.

## Documentation site (GitHub Pages)

The `docs/` folder is a static documentation website: overview, features, an interactive demo, how the analysis works, architecture, API reference, deployment, security, compliance, roadmap, FAQ and changelog. It is plain HTML, CSS and JavaScript, responsive, with dark mode and search.

1. Set `REPO_URL` in `scripts/docs_pages.py` to your repository URL.
2. Rebuild: `python scripts/build_docs.py` (page content lives in `scripts/docs_pages.py`).
3. Commit, then in GitHub go to **Settings > Pages > Deploy from a branch**, choose `main` and `/docs`.

Your docs will be at `https://<user>.github.io/<repo>/`. To preview locally: `python -m http.server -d docs 8100`.

## Configuration

All settings are environment variables (see `.env.example`):

| Variable | Default | Purpose |
| --- | --- | --- |
| `AI_PROVIDER` | `auto` | `auto`, `gemini`, `groq` or `anthropic`. Auto uses Anthropic if its key is set, else Gemini, else Groq |
| `GEMINI_API_KEY` | empty | Free-tier key from Google AI Studio |
| `GEMINI_MODEL` / `GEMINI_CHAT_MODEL` | `gemini-3.8-flash` | Gemini models for analysis and chat |
| `GROQ_API_KEY` | empty | Free Groq key; automatic backup when the main provider is rate-limited or down |
| `GROQ_MODEL` / `GROQ_CHAT_MODEL` | `openai/gpt-oss-120b` | Groq models |
| `GROQ_TOKENS_PER_MINUTE` | `8000` | Groq plan limit; backup requests are sized to fit |
| `AI_FALLBACK_ENABLED` | `true` | Turn the automatic backup off |
| `TRIAL_ENABLED` | `true` | Public free trial at `/try`: one analysis per visitor IP, no account |
| `TRIAL_RUNS_PER_IP` / `TRIAL_DAILY_LIMIT` | `1` / `30` | Per-IP and site-wide daily caps for the free trial |
| `OUTBOUND_PROXY` | `auto` | Proxy for AI calls; `auto` uses PythonAnywhere's `proxy.server:3128` when running there |
| `ANTHROPIC_API_KEY` | empty | Claude key. No key for either provider = demo mode |
| `ANALYSIS_MODEL` | `claude-opus-5-5` | Model for the full analysis |
| `CHAT_MODEL` | `claude-sonnet-5-5` | Model for follow-up chat and JSON repair |
| `WEB_SEARCH_ENABLED` | `true` | Live legal research |
| `WEB_SEARCH_MAX_USES` | `8` | Searches per request (cost and latency control) |
| `WEB_SEARCH_ALLOWED_DOMAINS` | India Code, Indian Kanoon, SCI, e-Gazette, MHA, PRS, LiveLaw, Bar & Bench, SCC Online, LatestLaws, Law Commission, eCourts, NALSA | Empty = whole web |
| `SECRET_KEY` | placeholder | **Must** change in production |
| `DATABASE_URL` | `sqlite:///data/nyayasathi.db` | Any SQLAlchemy URL |
| `UPLOAD_DIR` | `data/uploads` | Where files are stored |
| `MAX_UPLOAD_MB` | `15` | Per file |
| `ANALYSIS_BACKGROUND` | `true` | Run analyses as background jobs the browser polls |
| `SQLITE_WAL` | `false` | WAL journal; keep off on network filesystems (PythonAnywhere) |

## Project layout

```
app/
  main.py               FastAPI app, security headers, routers
  config.py             Settings (env / .env)
  database.py           SQLite engine and session
  models.py             User, Matter, Document, Analysis, Message
  schemas.py            API request/response models
  security.py           Password hashing, JWT cookie, CSRF check, rate limiter
  routers/
    auth.py             /api/auth/register | login | logout | me
    matters.py          matters, documents, analyses, chat, export
    pages.py            /, /login, /register, /app
  services/
    prompts.py          Versioned system prompts and the output JSON schema
    llm.py              Claude, Gemini and Groq clients behind one run(): fallback, search, attachments, JSON
    analysis.py         Orchestrates analysis and chat
    documents.py        Upload validation, text extraction, Claude content blocks
    verifier.py         Citation gate and law-era checks
    export.py           Markdown case brief
    demo.py             Sample output for demo mode
  templates/            landing, auth, app (single-page workspace)
  static/               css/app.css, js/app.js, js/auth.js
deploy/pythonanywhere/   setup.sh, update.sh, backup.sh
DEPLOY_PYTHONANYWHERE.md Step-by-step deployment guide
docs/                   Static documentation site for GitHub Pages (generated)
scripts/
  build_docs.py         Builds docs/ (layout, navigation, search index)
  docs_pages.py         Docs page content
tests/
```

## API overview

All mutating requests need the header `X-Requested-With: fetch` (CSRF protection for cookie auth).

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/auth/register` | Create account (sets session cookie) |
| POST | `/api/auth/login` | Log in |
| POST | `/api/auth/logout` | Log out |
| GET | `/api/auth/me` | Current user |
| GET / POST | `/api/matters` | List / create matters |
| GET / PATCH / DELETE | `/api/matters/{id}` | Read / update / delete a matter (with its documents, latest analysis, chat) |
| POST | `/api/matters/{id}/documents` | Upload files (multipart, field `files`) |
| DELETE | `/api/documents/{id}` | Remove a file |
| POST | `/api/matters/{id}/analyses` | Start an analysis job (202); takes about 1 to 3 minutes |
| GET | `/api/analyses/{id}` | Poll a job: `pending`, `running`, `done` or `failed` |
| GET | `/api/matters/{id}/analyses` | All analysis versions |
| POST | `/api/matters/{id}/chat` | Follow-up question grounded in the matter |
| GET | `/api/matters/{id}/export.md` | Download the case brief |

## Privacy and safety notes

- Each advocate sees only their own matters (checked on every request).
- Uploaded documents are treated as evidence, not instructions (prompt-injection guard in the prompt).
- The model is told to give lawful strategy only and to mask the names of victims of sexual offences.
- Before real client data: use an Anthropic plan with zero data retention, host in an Indian region, add HTTPS, backups and a privacy policy (DPDP Act 2023 and DPDP Rules 2025).

## Roadmap (next steps from the spec)

- Fact-sheet confirmation step before analysis
- Durable job queue (Celery or Temporal) when running several app instances
- Your own versioned BNS/BNSS/BSA corpus (India Code + gazettes) for retrieval, alongside web search
- DOCX export, bail application and quashing petition drafts
- PostgreSQL, per-firm workspaces, audit log
- Evaluation gold set reviewed by practising advocates
