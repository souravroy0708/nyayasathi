# Deploying NyayaSathi: GitHub + PythonAnywhere + GitHub Pages

| Piece | Where it runs | URL |
| --- | --- | --- |
| Code | GitHub repository | `https://github.com/<you>/nyayasathi` |
| Web app (FastAPI) | PythonAnywhere, ASGI sites (beta) | `https://<username>.pythonanywhere.com` |
| Documentation site | GitHub Pages from `/docs` | `https://<you>.github.io/nyayasathi/` |

Total time: about 20 minutes.

---

## Before you start

- A **GitHub** account.
- A **PythonAnywhere** account (pythonanywhere.com, or eu.pythonanywhere.com for the EU server).
- An AI key. **Free:** a Gemini key from https://aistudio.google.com/apikey (sign in with Google → **Create API key**). **Paid:** an Anthropic key from https://console.anthropic.com/. **Free backup (optional):** a Groq key from https://console.groq.com/keys (email sign-up, no card). It answers automatically when Gemini hits its free limit. With no key at all, the app runs in demo mode.

Things to know about PythonAnywhere:

1. **FastAPI runs on PythonAnywhere's ASGI hosting, which is in beta.** It is set up from a Bash console with the `pa` tool, not from the Web tab, and it may not show on the Web tab. PythonAnywhere says the commands may still change.
2. **Long requests are cut off.** That is why analyses run as **background jobs** that the browser polls (already built in; `ANALYSIS_BACKGROUND=true`).
3. **Free accounts can only reach allow-listed sites.** `api.anthropic.com`, Google's `*.googleapis.com` (used by Gemini) and `api.groq.com` (the free backup) are all on the allow-list. Web search runs on the AI provider's side, so no other sites are needed.
4. **Disk space is limited** (512 MB on the free plan). Uploaded PDFs and images count towards it.

---

## Part 1: Put the code on GitHub

On your computer, in the unzipped `nyayasathi` folder:

```bash
# 1. Point the docs at your repository (used for the GitHub links on the docs site)
#    Edit scripts/docs_pages.py and set:
#    REPO_URL = "https://github.com/<you>/nyayasathi"
python scripts/build_docs.py

# 2. Create an empty repository named "nyayasathi" on github.com (no README), then:
git init -b main            # skip if the folder already has .git
git add -A
git commit -m "NyayaSathi v0.1.1"
git remote add origin https://github.com/<you>/nyayasathi.git
git push -u origin main
```

`.env` and `data/` are in `.gitignore`, so your API key and database are never pushed. Check with `git status` before pushing.

The repository includes a GitHub Actions workflow (`.github/workflows/tests.yml`) that runs the tests on every push and checks that `docs/` was rebuilt.

> **Private repository?** Then PythonAnywhere needs credentials to clone it. Use a GitHub personal access token (fine-grained, read-only "Contents" on this repo) as the password when `git clone` asks, or add an SSH deploy key.

---

## Part 2: Deploy the app on PythonAnywhere

### Step 1: Create an API token

PythonAnywhere: **Account → API Token → Create a new API token**.

Then open a **new** Bash console (**Consoles → Bash**). New consoles pick up the token automatically.

### Step 2: Clone and run the setup script

In the Bash console:

```bash
git clone https://github.com/<you>/nyayasathi.git
cd nyayasathi
bash deploy/pythonanywhere/setup.sh
```

For an account on the EU server, pass your domain:

```bash
bash deploy/pythonanywhere/setup.sh <username>.eu.pythonanywhere.com
```

The script:

1. Creates a virtualenv at `~/.virtualenvs/nyayasathi` (Python 3.13, 3.12 or 3.11).
2. Installs `requirements.txt` and the `pythonanywhere` command-line tool.
3. Writes `.env` with a generated `SECRET_KEY` and production settings, and asks for a **Gemini key (free)** or, if you skip it, an Anthropic key. Input is hidden; press Enter twice for demo mode.
4. Checks that the app starts and creates the SQLite database.
5. Creates the ASGI website, or reloads it if it already exists, with this command:

```
~/.virtualenvs/nyayasathi/bin/uvicorn --app-dir ~/nyayasathi --uds ${DOMAIN_SOCKET} --proxy-headers --forwarded-allow-ips='*' app.main:app
```

### Step 3: Open the site

Go to `https://<username>.pythonanywhere.com`, create an advocate account and start a matter.

Check the deployment:

```bash
curl https://<username>.pythonanywhere.com/healthz
# {"status":"ok","demo_mode":false,"provider":"gemini","analysis_model":"gemini-flash-latest"}
```

`"demo_mode": true` means the API key is missing; see Troubleshooting.

### Doing it by hand instead of the script

```bash
python3.12 -m venv ~/.virtualenvs/nyayasathi
~/.virtualenvs/nyayasathi/bin/pip install -r ~/nyayasathi/requirements.txt pythonanywhere
cp ~/nyayasathi/.env.example ~/nyayasathi/.env
nano ~/nyayasathi/.env          # set ANTHROPIC_API_KEY, SECRET_KEY, ENVIRONMENT=production, COOKIE_SECURE=true
~/.virtualenvs/nyayasathi/bin/pa website create \
  --domain <username>.pythonanywhere.com \
  --command "/home/<username>/.virtualenvs/nyayasathi/bin/uvicorn --app-dir /home/<username>/nyayasathi --uds \${DOMAIN_SOCKET} --proxy-headers --forwarded-allow-ips='*' app.main:app"
```

---

## Part 3: Publish the docs on GitHub Pages

1. On GitHub, open the repository → **Settings → Pages**.
2. **Build and deployment → Source: Deploy from a branch**.
3. Branch: `main`, folder: `/docs` → **Save**.
4. After about a minute the site is live at `https://<you>.github.io/nyayasathi/`.

`docs/` holds plain HTML plus a `.nojekyll` file, so nothing is built on GitHub. To change docs content, edit `scripts/docs_pages.py`, run `python scripts/build_docs.py`, commit and push.

---

## Updating after you push new code

```bash
# On your computer
git add -A && git commit -m "Describe the change" && git push

# In a PythonAnywhere Bash console
cd ~/nyayasathi
bash deploy/pythonanywhere/update.sh            # add your domain for the EU server
```

`update.sh` pulls the code, updates dependencies, checks the app starts (this also adds any new database columns), and reloads the site.

### Adding or changing a key

```bash
cd ~/nyayasathi
bash deploy/pythonanywhere/set_key.sh GROQ_API_KEY     # or GEMINI_API_KEY, ANTHROPIC_API_KEY
```

It asks for the value with hidden input, saves it in `.env` (replacing any old value) and reloads the site. Then open `/healthz`: with Gemini and Groq both set it shows `"provider":"gemini","fallback":"groq"`.

---

## Daily backups (recommended)

PythonAnywhere: **Tasks → Create a scheduled task**, daily:

```
bash /home/<username>/nyayasathi/deploy/pythonanywhere/backup.sh
```

It keeps the last 14 copies of the database and uploads in `~/backups`. Download them now and then from the **Files** tab.

---

## Managing the site

```bash
PA=~/.virtualenvs/nyayasathi/bin/pa
$PA website get                                          # list your ASGI sites
$PA website get --domain <username>.pythonanywhere.com   # details
$PA website reload --domain <username>.pythonanywhere.com
$PA website delete --domain <username>.pythonanywhere.com
```

Logs (Files tab, or `tail -f` in a console):

```
/var/log/<username>.pythonanywhere.com.error.log    # app errors and uvicorn messages
/var/log/<username>.pythonanywhere.com.server.log   # requests
/var/log/<username>.pythonanywhere.com.access.log
```

---

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `No PythonAnywhere API token found` | Create the token (Account → API Token), then open a **new** Bash console. |
| `pa website create` says ASGI sites aren't available for your account | ASGI hosting is in beta. Use **Send feedback** on PythonAnywhere to ask for access, or upgrade your plan. |
| `/healthz` shows `"demo_mode": true` | Put a key in `~/nyayasathi/.env` (`GEMINI_API_KEY=...` or `ANTHROPIC_API_KEY=...`), then `pa website reload`. |
| "Could not reach Gemini: [Errno 101] Network is unreachable" | The website process is not using PythonAnywhere's proxy. Update to the latest code (it sets `http://proxy.server:3128` automatically; `/healthz` shows `"outbound_proxy": true`). If it persists, add `OUTBOUND_PROXY=http://proxy.server:3128` to `.env` and reload. |
| "Gemini's free-tier limit was reached" | Free Gemini keys allow a limited number of requests per minute and per day. Add a free Groq key (`set_key.sh GROQ_API_KEY`) so the backup takes over, wait, or add billing in Google AI Studio. |
| Analysis starts with "BACKUP AI: … on Groq" | Gemini hit its limit and the free backup answered. It has no web search, so it is shorter and unverified. Run it again later for a full analysis. |
| "Live web research was not available on your AI plan" | Your Gemini project has no Google Search grounding quota left. The analysis still ran but nothing could be checked against a source. |
| Site shows an error page | Read the error log above. Check by hand: `cd ~/nyayasathi && ~/.virtualenvs/nyayasathi/bin/python -c "import app.main"` |
| `Set a strong SECRET_KEY before running in production` | `.env` still has the placeholder secret. Generate one: `python3 -c "import secrets; print(secrets.token_urlsafe(48))"` |
| Can't log in; the browser drops the cookie | `COOKIE_SECURE=true` needs HTTPS. Always use the `https://` address. |
| Analysis fails with "API key is invalid" | Check the key in `.env`, then reload. |
| Analysis fails with a connection or 403 error to Anthropic | On a free account, check that `api.anthropic.com` is still on PythonAnywhere's allow-list. |
| "The analysis was interrupted" | The site restarted during an analysis (a reload, for example). Run it again. |
| `database is locked` | Keep `SQLITE_WAL=false` on PythonAnywhere. |
| Disk quota exceeded | Delete old matters (removes their files), or upgrade the plan. |

---

## Going live with real client data

- [ ] A paid AI plan that does not use your data for training: Anthropic with zero data retention, or Gemini **paid** tier. Do not put real client data through Gemini's free tier.
- [ ] `ENVIRONMENT=production`, a unique `SECRET_KEY`, `COOKIE_SECURE=true` (the setup script sets these).
- [ ] Daily backups scheduled and tested (restore one).
- [ ] Privacy policy, terms, and a grievance contact published (DPDP Act 2023 and Rules 2025).
- [ ] A custom domain with HTTPS if you need one: `pa website create-autorenew-cert --domain <your-domain>`.
- [ ] One web process with SQLite is fine for a pilot. Move to PostgreSQL before scaling out.
