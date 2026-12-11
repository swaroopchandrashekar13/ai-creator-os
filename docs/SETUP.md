# Setup

You run AI Creator OS on a machine you control (laptop, home server or a cloud VM).
Every key and token stays on that machine: in `backend/.env` or encrypted in its
database. Nothing needs to be shared with anyone, including Claude.

## 1. Install and start

See the README quick start, or with Docker:

```bash
cp .env.example backend/.env      # fill in OWNER_TOKEN and ENCRYPTION_KEY
mkdir -p secrets data
docker compose up --build         # dashboard at http://localhost:8000
```

Without any keys the pipeline already works end to end using the offline
providers (template script composer from the curated seed packs, Kokoro voice,
motion graphics). Uploading needs step 2.

## 2. Connect a YouTube channel (official API, OAuth)

Do this signed in to the Google account that owns or manages the channel.

1. Open the Google Cloud console (console.cloud.google.com) and create a project, e.g. "creator-os".
2. **APIs & Services → Library**: enable **YouTube Data API v3** and **YouTube Analytics API**.
3. **OAuth consent screen** (Google Auth Platform): user type *External*, fill in the app
   name and your email. While the app is in *Testing*, add your own Google account
   under *Test users*.
4. **Credentials → Create credentials → OAuth client ID → Web application**.
   Add the authorised redirect URI
   `http://localhost:8000/api/youtube/oauth/callback`
   (or `https://your-domain/api/youtube/oauth/callback` if you host it; then set
   `CREATOR_OS_YOUTUBE_REDIRECT_URI` to match).
5. Download the client JSON and save it as `secrets/client_secret.json`
   (Docker) or the path in `CREATOR_OS_YOUTUBE_CLIENT_SECRETS_FILE`.
   Treat it like a password: don't commit it or send it to anyone.
6. In the dashboard: **Settings → Connect YouTube**. You sign in on Google's own
   page and grant upload, read, caption and analytics access. The refresh token is
   stored encrypted with your `ENCRYPTION_KEY`.

Things Google enforces that affect the first uploads:

- **Unverified API projects upload as private.** Google restricts videos uploaded
  through API projects that haven't passed its YouTube API compliance audit to
  private viewing. Until your project is audited, uploads (including the
  "unlisted" calibration uploads) may be locked to private; you can still watch
  them in YouTube Studio. The audit is requested through Google's *YouTube API
  Services Audit and Quota Extension* form.
- **Testing-mode tokens expire.** While the consent screen is in *Testing*, Google
  expires refresh tokens after about 7 days; reconnect in Settings, or move the
  app to *In production*.
- **Quota.** New projects get a daily quota (10,000 units by default). Uploads are
  by far the most expensive call; check Google's current quota table. The client
  stops and reports a quota error rather than retrying it.
- **Custom thumbnails** need a phone-verified channel. If not verified, the upload
  still succeeds and the thumbnail step is reported as failed.

## 3. Optional: Gemini (better scripts and live fact-checking)

Use **either** an API key **or** your Google account. If both are set, the API key is used.

**Option A: a free API key**

1. Create a key in Google AI Studio (aistudio.google.com → Get API key).
2. Enter it either in `backend/.env` as `CREATOR_OS_GEMINI_API_KEY`, or in the
   dashboard under **Settings → AI provider keys** (stored encrypted, never shown again).

**Option B: sign in with your Google account (no key)**

This reuses the Google Cloud project and OAuth client from step 2.

1. In that project, **APIs & Services → Library**: enable the **Generative Language API**.
2. **Credentials → your OAuth client ID**: add a second authorised redirect URI,
   `http://localhost:8000/api/gemini/oauth/callback`
   (or `https://your-domain/api/gemini/oauth/callback` if you host it; it is derived
   from `CREATOR_OS_YOUTUBE_REDIRECT_URI`, or set `CREATOR_OS_GEMINI_REDIRECT_URI`).
3. **Google Auth Platform → Data access**: add the scope
   `https://www.googleapis.com/auth/generative-language.retriever` (optional while the
   app is in *Testing*; required before publishing it for other users).
4. In the dashboard: **Settings → Connect Gemini with Google**, sign in on Google's page,
   then press **Test Gemini**. The refresh token is stored encrypted with your `ENCRYPTION_KEY`.

Requests send your access token and your project ID (`x-goog-user-project`, read from
the client file or `CREATOR_OS_GEMINI_QUOTA_PROJECT`), so usage counts against that
project's Gemini quota. While the consent screen is in *Testing* the sign-in expires
after about 7 days; reconnect in Settings. If **Test Gemini** reports a scope or
permission error, set `CREATOR_OS_GEMINI_OAUTH_SCOPES` to
`https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/generative-language.retriever`
(broader access), restart, and connect again.

This is Google's official OAuth for the Gemini API. A Gemini app, ChatGPT or Claude.ai
subscription login can't be used: those services offer no sign-in for other apps.

With Gemini, Research uses Gemini with Google Search grounding for any topic,
Fact Checking re-verifies every claim live, and the Scriptwriter writes original
scripts instead of composing from the seed packs. Keep
`CREATOR_OS_GEMINI_FREE_TIER=true` only while the key is on the free tier. Free-tier
terms differ from paid terms (for example on how Google may use prompts); read them
before you rely on it.

## 3b. Optional: let Claude Desktop write the scripts (MCP, no API key)

Claude Desktop can act as the scriptwriter through an MCP server, using your own Claude
plan instead of an API key. Claude reads the verified facts for a run, writes the script in
the chat and submits it; research, fact-checking, the quality gate, voice, rendering, QA and
compliance still run here. Approval and upload stay in the dashboard: the MCP tools cannot upload.

1. Keep the AI Creator OS server running (step 1). The MCP server talks to it at
   `CREATOR_OS_MCP_API_URL` (default `http://127.0.0.1:8000`) with the owner token from `backend/.env`.
2. Claude Desktop → **Settings → Developer → Edit Config** and add (use your own absolute paths;
   on macOS/Linux the command is `backend/.venv/bin/python`):

   ```json
   {
     "mcpServers": {
       "ai-creator-os": {
         "command": "C:\\path\\to\\ai-creator-os\\backend\\.venv\\Scripts\\python.exe",
         "args": ["-m", "creator_os.mcp_server"],
         "env": {"PYTHONPATH": "C:\\path\\to\\ai-creator-os\\backend", "PYTHONUTF8": "1"}
       }
     }
   }
   ```
3. Quit Claude Desktop completely (also from the system tray / menu bar) and start it again.
   **ai-creator-os** appears under the tools (connectors) menu in a chat.
4. Ask, for example: *"Use AI Creator OS to make a video about the Mars Climate Orbiter."*
   Claude calls `start_video`, writes the script from the brief, `submit_script`, then follows
   production with `get_run_status`. If the quality review sends the script back, Claude gets the
   feedback and revises. When the run reaches *awaiting approval*, watch and approve it in the dashboard.

Tools: `list_topics`, `start_video`, `get_script_brief`, `submit_script`, `get_run_status`,
`list_runs`, `cancel_run`. Runs started this way show the status *awaiting script* in the dashboard
until Claude submits. Scheduled (unattended) runs can't use Claude Desktop, because a chat has to
be open; they keep using Gemini or the offline composer. Usage counts against your Claude plan's limits.

## 4. Optional: PostgreSQL and S3

- PostgreSQL: `pip install "psycopg[binary]"`, set `CREATOR_OS_DATABASE_URL=postgresql+psycopg://…`.
- S3: `pip install boto3`, set `CREATOR_OS_STORAGE_BACKEND=s3` and `CREATOR_OS_S3_BUCKET`;
  credentials come from the standard AWS environment or instance role, never from this app's config.

## 5. Exposing the dashboard beyond your machine

The compose file binds to 127.0.0.1 only. To reach it remotely, put it behind a
reverse proxy with HTTPS (Caddy, nginx, Cloudflare Tunnel) and keep a long
`CREATOR_OS_OWNER_TOKEN`. Without an owner token the API refuses non-local requests.
