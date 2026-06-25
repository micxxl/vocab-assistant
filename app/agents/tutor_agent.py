"""
Vocabulary Tutor Agent
-----------------------
Given a word, generates phonetic symbol, part of speech, Chinese meaning,
common collocations, synonyms, and antonyms via a single LLM call.

Uses the free Gemini API tier - no payment required. Get a key at
https://aistudio.google.com/apikey
"""
import os
import json
from google import genai

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

MODEL = "gemini-2.5-flash"

PROMPT_TEMPLATE = """You are the Vocabulary Tutor Agent for an English learning app
aimed at Chinese-speaking learners. Given a single English word, produce
learning material for it.

Word: {word}

Respond with ONLY a JSON object and nothing else (no markdown fences, no
commentary), in this exact shape:
{{
  "phonetic": "IPA transcription, e.g. /uh-BAN-duhn/ in simplified form",
  "part_of_speech": "e.g. verb, noun, adjective",
  "chinese_meaning": "concise Chinese definition",
  "collocations": "2-4 common collocations, comma separated",
  "synonyms": "2-4 synonyms, comma separated",
  "antonyms": "1-3 antonyms, comma separated, or empty string if none exist"
}}
"""


def _extract_json(raw: str) -> dict:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)


def generate_tutor_info(word: str) -> dict:
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=PROMPT_TEMPLATE.format(word=word),
        )
        return _extract_json(response.text)
    except Exception:
        return {}
