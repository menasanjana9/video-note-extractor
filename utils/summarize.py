"""
summarize.py
-------------
Sends a transcript to Llama 3.3 (via Groq's free API) and asks it to produce:
  - Organized notes
  - Important timestamps
  - Clear action items

Requires a GROQ_API_KEY environment variable to be set.
Get a completely free key (no credit card needed) at: https://console.groq.com/keys
"""

import json
import os
import requests


SYSTEM_PROMPT = """You are an expert note-taker. You will be given a transcript
of a video, lecture, or meeting, broken into timestamped segments.

Produce a JSON object with exactly these keys:
  "title": a short descriptive title for the content
  "summary": a 2-4 sentence overview
  "notes": a list of organized bullet-point notes covering the key ideas,
           grouped under short topic headings where useful
  "timestamps": a list of {"time": "MM:SS", "label": "short description"}
                for the 5-10 most important moments
  "action_items": a list of clear, concrete action items or takeaways
                  (if none apply, return an empty list)

Return ONLY valid JSON. No markdown formatting, no code fences, no extra text.
"""


def _build_transcript_prompt(segments: list) -> str:
    """Formats timestamped segments into a compact text block for the LLM."""
    lines = []
    for seg in segments:
        start_min, start_sec = divmod(int(seg["start"]), 60)
        lines.append(f"[{start_min:02d}:{start_sec:02d}] {seg['text']}")
    return "\n".join(lines)


def generate_notes(segments: list, api_key=None) -> dict:
    """
    Calls the Groq API (free) to turn a transcript into structured notes.

    Args:
        segments: List of {start, end, text} dicts from transcribe_audio().
        api_key: Groq API key. Falls back to GROQ_API_KEY env var.

    Returns:
        A dict with keys: title, summary, notes, timestamps, action_items.
    """
    key = api_key or os.environ.get("GROQ_API_KEY")
    if not key:
        raise ValueError(
            "No Groq API key found. Set the GROQ_API_KEY "
            "environment variable or pass one in directly. "
            "Get a free key at https://console.groq.com/keys"
        )

    transcript_text = _build_transcript_prompt(segments)

    # Guard against extremely long transcripts exceeding context limits.
    max_chars = 40000
    if len(transcript_text) > max_chars:
        transcript_text = transcript_text[:max_chars] + "\n...[truncated]"

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        json={
            "model": "llama-3.3-70b-versatile",
            "max_tokens": 2000,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": transcript_text},
            ],
        },
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()
    raw_text = data["choices"][0]["message"]["content"].strip()

    # Defensive parsing in case the model wraps output in code fences anyway.
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        return {
            "title": "Notes",
            "summary": "",
            "notes": [raw_text],
            "timestamps": [],
            "action_items": [],
        }