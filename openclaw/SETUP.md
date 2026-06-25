# OpenClaw + Telegram Setup

This connects Telegram to your Vocab Wire backend so users can text
`add sanction`, `query sanction`, `review`, or `quiz` and get real replies.

OpenClaw runs as its own process, separate from your FastAPI backend. It can
run on the same Railway service (in a second container/process) or on a
small separate server - either is fine for this assignment. The instructions
below assume you run it on the same machine as (or right next to) your
deployed backend, since it needs to reach `/im/command` over HTTP.

---

## 1. Create the Telegram bot

1. Open Telegram, search for **@BotFather**.
2. Send `/newbot` and follow the prompts (pick a name and a username ending in `bot`).
3. BotFather gives you a token like `123456789:ABCdefGhIJKlmNoPQRstuVwxyZ`. Save it.

---

## 2. Install OpenClaw

On the server where it will run (needs Node 22.19+ or Node 24):

```bash
npm install -g openclaw@latest
```

Set your environment variables (don't hardcode these anywhere):

```bash
export ANTHROPIC_API_KEY=sk-ant-your-key-here
export TELEGRAM_BOT_TOKEN=123456789:ABCdefGhIJKlmNoPQRstuVwxyZ
```

Note: this `ANTHROPIC_API_KEY` is only for OpenClaw's own internal reasoning
(deciding to run the skill below) - it's separate from your backend, which
now uses `GOOGLE_API_KEY` (Gemini, free tier) for the actual vocabulary
agents. OpenClaw barely uses this key for our purposes - it's just following
the one rule in the skill file - so the free Anthropic trial credit covers
it for the whole semester. If OpenClaw's onboarding wizard offers other free
providers (e.g. a local Ollama model), that works too.

Run the guided setup, which configures the LLM provider and installs OpenClaw
as a background service:

```bash
openclaw onboard --install-daemon
```

When it asks for a channel, choose **Telegram** and it will pick up
`TELEGRAM_BOT_TOKEN` automatically. (If you skip this step, the minimal
config in `openclaw.json.example` - copied to `~/.openclaw/openclaw.json` -
also works, since OpenClaw reads the token from the env var either way.)

---

## 3. Install the Vocab Wire skill

Copy the skill folder into OpenClaw's skills directory:

```bash
mkdir -p ~/.openclaw/workspace/skills
cp -r openclaw/skills/vocab-wire ~/.openclaw/workspace/skills/
```

Edit `~/.openclaw/workspace/skills/vocab-wire/SKILL.md` and replace
`YOUR-APP-NAME.up.railway.app` (in two places) with your actual deployed
backend URL from Railway.

---

## 4. Start it and test

```bash
openclaw dashboard      # opens the local Control UI to sanity-check the agent
```

Then in Telegram, search for your bot's username, hit **Start**, and send:

```
add sanction
```

Watch logs live if anything looks wrong:

```bash
openclaw logs --follow
```

Common issues:
- **Bot never replies** → token is wrong; re-check `TELEGRAM_BOT_TOKEN`, or run `openclaw doctor`
- **Bot replies but ignores the skill / makes up its own answer** → the skill
  didn't load, or its `description` wasn't specific enough for the agent to
  pick it; check `openclaw skills` (or the dashboard) to confirm it's listed
- **curl fails inside the skill** → your backend URL is wrong or not
  publicly reachable yet; test it yourself first with:
  ```bash
  curl -X POST https://YOUR-APP-NAME.up.railway.app/im/command \
    -H "Content-Type: application/json" \
    -d '{"text":"add sanction"}'
  ```

---

## 5. For your project report

This satisfies §3.1 (OpenClaw + Telegram integration) and demonstrates the
required pattern: OpenClaw is the IM bridge, while the actual Agent logic
(Example Search Agent + Tutor Agent) lives in your own backend - which is
exactly what the grading rubric is checking for under "Agent Design."
