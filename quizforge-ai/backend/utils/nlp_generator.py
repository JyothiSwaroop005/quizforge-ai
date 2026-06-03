"""
NLP Question Generator — powered by Groq API (LLaMA 3.1 8B).
Generates quiz questions with Bloom's Taxonomy alignment.
"""

import os
import json
import re
from groq import Groq
from models.bloom_taxonomy import BLOOM_METADATA, tag_bloom_level

# Lazy client initialization to ensure dotenv has loaded first
_client = None


def _get_client() -> Groq:
    """Get or create the Groq client (lazy init to respect dotenv load order)."""
    global _client
    if _client is None:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key or api_key == "your_groq_api_key_here":
            raise RuntimeError(
                "GROQ_API_KEY is not configured. "
                "Add your key to .env — get one at https://console.groq.com/keys"
            )
        _client = Groq(api_key=api_key)
    return _client


# Build Bloom's prompt descriptions from the shared metadata
BLOOM_PROMPTS = {
    key: f"{meta['label']} — {meta['description']} (verbs: {', '.join(meta['verbs'])})"
    for key, meta in BLOOM_METADATA.items()
}
BLOOM_PROMPTS["all"] = (
    "mixed across all Bloom's Taxonomy levels "
    "(remember, understand, apply, analyze, evaluate, create)"
)

TYPE_DESCRIPTIONS = {
    "mcq": "multiple choice with 4 options (A/B/C/D)",
    "tf":  "true/false",
    "sa":  "short answer (open-ended, no options)",
}

LANGUAGE_NAMES = {
    "en": "English", "hi": "Hindi", "te": "Telugu", "ta": "Tamil",
    "kn": "Kannada", "ml": "Malayalam", "mr": "Marathi", "gu": "Gujarati",
    "bn": "Bengali", "pa": "Punjabi", "or": "Odia", "as": "Assamese",
    "ur": "Urdu", "sa": "Sanskrit", "ne": "Nepali", "si": "Sinhala",
    "my": "Myanmar", "ks": "Kashmiri", "sd": "Sindhi", "mai": "Maithili",
    "bho": "Bhojpuri", "doi": "Dogri", "kok": "Konkani",
}


def generate_questions(
    text: str,
    num: int = 10,
    types: list[str] | None = None,
    language: str = "en",
    bloom_level: str = "all",
) -> list[dict]:
    """
    Generate quiz questions from document text using Groq (LLaMA 3.1).

    Args:
        text: Extracted document text (will be truncated to ~3000 words).
        num: Number of questions to generate.
        types: List of question types: 'mcq', 'tf', 'sa'.
        language: Output language ISO code.
        bloom_level: Bloom's Taxonomy level filter.

    Returns:
        List of question dicts ready for the quiz route.
    """
    if types is None:
        types = ["mcq", "tf"]

    # Truncate text to avoid hitting token limits (free tier is 6000 TPM max)
    words = text.split()
    trimmed_text = " ".join(words[:1000])

    type_desc = ", ".join(TYPE_DESCRIPTIONS[t] for t in types if t in TYPE_DESCRIPTIONS)
    bloom_desc = BLOOM_PROMPTS.get(bloom_level, BLOOM_PROMPTS["all"])
    lang_name  = LANGUAGE_NAMES.get(language, "English")

    system_prompt = """You are an expert educational assessment designer specializing in Bloom's Taxonomy.
You generate high-quality quiz questions from provided document content.
You ALWAYS respond with valid JSON only — no preamble, no markdown fences, no explanation.
Every question must be directly based on the provided text."""

    user_prompt = f"""Generate exactly {num} quiz questions from the document text below.

Question types to include: {type_desc}
Bloom's Taxonomy level: {bloom_desc}
Output language: {lang_name}

RULES:
- Base every question strictly on the provided text
- Distribute question types as evenly as possible across the requested types
- For MCQ: provide exactly 4 options, mark the correct answer index (0-3)
- For True/False: the statement must be clearly true or false based on the text
- For Short Answer: the question should be open-ended and thought-provoking
- Tag each question with its actual Bloom's level (remember/understand/apply/analyze/evaluate/create)
- All output (questions, options, answers) must be in {lang_name}

Return a JSON array with this exact structure (no extra keys, no markdown):
[
  {{
    "id": 1,
    "type": "mcq",
    "bloom": "remember",
    "text": "Question text here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "answer": 0
  }},
  {{
    "id": 2,
    "type": "tf",
    "bloom": "understand",
    "text": "True or False: Statement here.",
    "answer": true
  }},
  {{
    "id": 3,
    "type": "sa",
    "bloom": "create",
    "text": "Open-ended question here?",
    "answer": null
  }}
]

DOCUMENT TEXT:
{trimmed_text}"""

    client = _get_client()
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=4096,
    )

    raw = response.choices[0].message.content.strip()
    return _parse_questions(raw, bloom_level)


def _parse_questions(raw: str, target_bloom: str = "all") -> list[dict]:
    """Parse Groq's JSON response into a clean question list."""
    # Strip markdown fences if model added them anyway
    raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
    raw = re.sub(r"\s*```$", "", raw, flags=re.MULTILINE)
    raw = raw.strip()

    questions = json.loads(raw)
    if not isinstance(questions, list):
        raise ValueError("Expected a JSON array from Groq")

    # Valid Bloom's levels from the shared metadata
    valid_levels = set(BLOOM_METADATA.keys())

    # Normalize and validate each question
    cleaned = []
    for i, q in enumerate(questions):
        q["id"] = i + 1

        # Ensure bloom level is valid; fall back using the shared taxonomy helper
        if q.get("bloom") not in valid_levels:
            q["bloom"] = tag_bloom_level(q.get("text", ""), target_bloom)

        # Ensure type is valid
        if q.get("type") not in {"mcq", "tf", "sa"}:
            q["type"] = "mcq"

        # MCQ validation
        if q["type"] == "mcq":
            if not isinstance(q.get("options"), list) or len(q["options"]) != 4:
                continue
            if not isinstance(q.get("answer"), int) or not (0 <= q["answer"] <= 3):
                q["answer"] = 0

        # TF validation
        elif q["type"] == "tf":
            q["answer"] = bool(q.get("answer", True))

        # SA
        elif q["type"] == "sa":
            q["answer"] = None
            q.pop("options", None)

        cleaned.append(q)

    return cleaned
