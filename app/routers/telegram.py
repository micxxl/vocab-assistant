"""
Direct Telegram webhook integration.
--------------------------------------
Registers a webhook with Telegram so messages go directly to this FastAPI
backend on Railway — no OpenClaw needed, no VPN issues.

Setup (run once after deploying to Railway):
  POST https://vocab-assistant-production.up.railway.app/telegram/setup
"""
import os
import httpx
from fastapi import APIRouter, Request
from .im import handle_command

router = APIRouter(prefix="/telegram", tags=["telegram"])

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
RAILWAY_URL = os.getenv("RAILWAY_PUBLIC_DOMAIN", "")
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"


async def send_message(chat_id: int, text: str):
    async with httpx.AsyncClient() as client:
        await client.post(
            f"{TELEGRAM_API}/sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=10,
        )


@router.post("/webhook")
async def telegram_webhook(request: Request):
    data = await request.json()
    message = data.get("message") or data.get("edited_message")
    if not message:
        return {"ok": True}

    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()
    if not text:
        return {"ok": True}

    from ..database import SessionLocal
    db = SessionLocal()
    try:
        result = handle_command({"text": text}, db)
        await send_message(chat_id, result["reply"])
    finally:
        db.close()

    return {"ok": True}


@router.post("/setup")
async def setup_webhook():
    """Call this once to register the webhook with Telegram."""
    if not BOT_TOKEN:
        return {"error": "TELEGRAM_BOT_TOKEN not set"}

    domain = RAILWAY_URL or "vocab-assistant-production.up.railway.app"
    webhook_url = f"https://{domain}/telegram/webhook"

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{TELEGRAM_API}/setWebhook",
            json={"url": webhook_url},
            timeout=10,
        )
        return resp.json()


@router.get("/status")
async def webhook_status():
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{TELEGRAM_API}/getWebhookInfo",
            timeout=10,
        )
        return resp.json()
