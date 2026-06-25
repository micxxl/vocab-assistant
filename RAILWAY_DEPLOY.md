# Deploying to Railway

This deploys your FastAPI backend (which also serves the frontend as static
files) with a managed Postgres database, publicly accessible from desktop
and mobile.

---

## 1. Push your code to GitHub

Railway deploys from a GitHub repo. If you haven't already:

```bash
cd vocab-assistant
git init
git add .
git commit -m "Initial commit"
```

Create a repo on GitHub, then:

```bash
git remote add origin https://github.com/<you>/vocab-assistant.git
git push -u origin main
```

**Double check `.gitignore` excludes `.env`** so you don't commit real keys.

```
.env
__pycache__/
*.db
```

---

## 2. Create the Railway project

1. Go to [railway.com](https://railway.com), sign in with GitHub.
2. **New Project → Deploy from GitHub repo** → select `vocab-assistant`.
3. Railway detects your `Dockerfile` automatically and builds from it.

---

## 3. Add a Postgres database

1. In your Railway project, click **+ New → Database → Add PostgreSQL**.
2. Railway provisions it and exposes a `DATABASE_URL` variable automatically
   *inside that Postgres service*. You need to reference it from your app
   service:
   - Open your **backend service → Variables**.
   - Add `DATABASE_URL` and set its value by referencing the Postgres
     service variable (Railway's variable picker lets you select
     `Postgres.DATABASE_URL` directly - this keeps it in sync automatically).

---

## 4. Set your other environment variables

On the backend service's **Variables** tab, add:

```
GOOGLE_API_KEY=your-real-gemini-key
```

Get this free at https://aistudio.google.com/apikey - no payment method needed.

(`DATABASE_URL` is already set from step 3. You don't need
`TELEGRAM_BOT_TOKEN` here - that belongs to wherever OpenClaw runs.)

---

## 5. Deploy and get your public URL

Railway redeploys automatically on every push. Once the build finishes:

1. Go to **Settings → Networking → Generate Domain**.
2. You'll get something like `https://vocab-assistant-production.up.railway.app`.
3. Open it on your phone and your laptop to confirm both work - this
   satisfies the "desktop and mobile access" requirement (§3.2).

Test the API directly:

```bash
curl https://vocab-assistant-production.up.railway.app/health
```

Should return `{"status":"ok"}`.

---

## 6. Plug the URL back into OpenClaw

Go back to `openclaw/skills/vocab-wire/SKILL.md` and replace
`YOUR-APP-NAME.up.railway.app` with your real Railway domain from step 5.

---

## Where should OpenClaw itself run?

OpenClaw doesn't need to be publicly reachable - in default polling mode it
only makes *outbound* requests to Telegram and to your backend, so:

- **Simplest for grading**: run it on your own laptop (`openclaw onboard --install-daemon`) and keep it running while you record your demo video and while graders test it.
- **More robust**: add a second Railway service from the same repo, with a
  custom start command that installs and runs OpenClaw as a Node process
  (`npm install -g openclaw && openclaw onboard --install-daemon --non-interactive`,
  adjusting flags per `openclaw --help` since onboarding is normally
  interactive). This keeps the bot live even when your laptop is off.

For a course project, running it locally during your demo and submission
window is generally sufficient - just be clear about this in your report.
