"""
Example Search Agent
---------------------
Given a target word, this agent:
  1. Searches the web (using Gemini's built-in Google Search grounding tool)
  2. Finds an article that genuinely contains the word
  3. Extracts one authentic example sentence
  4. Translates it into Chinese
  5. Returns the source name and URL, taken from the model's real grounding
     metadata (not self-reported) so it can't be hallucinated.

This satisfies the project's "Example Search Agent" requirement: it calls an
external tool (web search) rather than just doing a single LLM call.

Uses the free Gemini API tier - no payment required. Get a key at
https://aistudio.google.com/apikey
"""
import os
import json
from google import genai
from google.genai import types

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

MODEL = "gemini-2.5-flash"

TRUSTED_DOMAINS = [
    "reuters.com",
    "bbc.com",
    "apnews.com",
    "theguardian.com",
    "npr.org",
    "nytimes.com",
]

PROMPT_TEMPLATE = """You are the Example Search Agent for an English vocabulary app.

Search the web for a real, recent news article from a major outlet (Reuters,
BBC, AP News, The Guardian, NPR, or The New York Times) that naturally
contains the exact target word: "{word}"

Extract ONE genuine sentence from that article that uses the word, then
translate it into natural, fluent Chinese.

Respond with ONLY a JSON object and nothing else (no markdown fences, no
commentary), in this exact shape:
{{
  "example_sentence": "...",
  "translation_zh": "..."
}}

If you genuinely cannot find an example after searching, set both fields to
null.
"""


def _extract_json(raw: str) -> dict:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)


def _pick_source(grounding_chunks):
    """Prefer a chunk that's actually from one of our trusted domains;
    fall back to whatever the model searched. Note: Gemini returns these as
    Google-proxied redirect URLs, not the raw article URL - they still work
    as "view source" links, they just route through Google first."""
    if not grounding_chunks:
        return None, None
    for chunk in grounding_chunks:
        web = getattr(chunk, "web", None)
        if web and web.title:
            for domain in TRUSTED_DOMAINS:
                if domain.split(".")[0] in web.title.lower():
                    return web.title, web.uri
    first = getattr(grounding_chunks[0], "web", None)
    return (first.title, first.uri) if first else (None, None)


def find_example(word: str) -> dict:
    try:
        config = types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())]
        )
        response = client.models.generate_content(
            model=MODEL,
            contents=PROMPT_TEMPLATE.format(word=word),
            config=config,
        )
        parsed = _extract_json(response.text)

        source_name, source_url = None, None
        if response.candidates and response.candidates[0].grounding_metadata:
            chunks = response.candidates[0].grounding_metadata.grounding_chunks
            source_name, source_url = _pick_source(chunks)

        return {
            "word": word,
            "example_sentence": parsed.get("example_sentence"),
            "translation_zh": parsed.get("translation_zh"),
            "source_name": source_name,
            "source_url": source_url,
        }

    except Exception as e:
        return {
            "word": word,
            "example_sentence": None,
            "translation_zh": None,
            "source_name": None,
            "source_url": None,
            "error": str(e),
        }
