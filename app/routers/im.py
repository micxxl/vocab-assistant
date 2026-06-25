"""
IM command handler.
--------------------
OpenClaw should be configured to forward incoming Telegram messages here as:
  POST /im/command   { "text": "<raw message>" }
and reply to the user with the returned "reply" string.

This keeps OpenClaw itself simple (just a relay) - all the logic for parsing
commands like "add sanction", "query sanction", "review", "quiz" lives here.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import models, schemas
from ..database import get_db
from .words import _create_word

router = APIRouter(prefix="/im", tags=["im"])


@router.post("/command")
def handle_command(payload: dict, db: Session = Depends(get_db)):
    text = (payload.get("text") or "").strip()
    lower = text.lower()

    if lower.startswith("add "):
        word = text[4:].strip()
        if not word:
            return {"reply": "Usage: add <word>"}
        try:
            w = _create_word(schemas.WordCreate(word=word), db)
        except Exception as e:
            return {"reply": f"Couldn't add '{word}': {e}"}
        return {
            "reply": (
                f"\u2705 Added: {w.word} {w.phonetic or ''}\n"
                f"Meaning: {w.chinese_meaning or 'N/A'}\n"
                f"Example: {w.example_sentence or 'N/A'}\n"
                f"Translation: {w.example_translation or 'N/A'}\n"
                f"Source: {w.source_name or 'N/A'}\n{w.source_url or ''}"
            )
        }

    if lower.startswith("query "):
        word = text[6:].strip().lower()
        w = db.query(models.Word).filter(models.Word.word == word).first()
        if not w:
            return {"reply": f"'{word}' is not in your vocabulary yet. Try: add {word}"}
        return {
            "reply": (
                f"{w.word} {w.phonetic or ''}\n"
                f"{w.chinese_meaning or ''}\n"
                f"Example: {w.example_sentence or 'N/A'}\n"
                f"{w.example_translation or ''}"
            )
        }

    if lower == "review":
        w = db.query(models.Word).order_by(func.random()).first()
        if not w:
            return {"reply": "Your vocabulary is empty. Add a word first, e.g.: add abandon"}
        w.review_count += 1
        db.commit()
        return {"reply": f"\U0001F4D6 Review: {w.word}\n{w.chinese_meaning}\n{w.example_sentence}"}

    if lower == "quiz":
        w = db.query(models.Word).order_by(func.random()).first()
        if not w:
            return {"reply": "Your vocabulary is empty. Add a word first, e.g.: add abandon"}
        return {"reply": f"\u2753 What does '{w.word}' mean? Reply with your guess."}

    return {"reply": "Commands:\nadd <word>\nquery <word>\nreview\nquiz"}
