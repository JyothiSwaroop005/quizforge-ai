"""
Bloom's Taxonomy metadata and helpers.
Tagging is now handled by Groq directly in the prompt — this module
provides descriptions and UI metadata only.
"""

from typing import Literal

BloomLevel = Literal["remember", "understand", "apply", "analyze", "evaluate", "create"]

BLOOM_METADATA: dict[str, dict] = {
    "remember": {
        "label": "L1 — Remember",
        "description": "Retrieve relevant knowledge from long-term memory.",
        "verbs": ["Define", "List", "Recall", "Name", "Identify"],
        "color": "#7fb3e8",
        "bg": "#1a3a5c",
    },
    "understand": {
        "label": "L2 — Understand",
        "description": "Construct meaning from instructional messages.",
        "verbs": ["Explain", "Summarize", "Classify", "Compare"],
        "color": "#7dd4a0",
        "bg": "#1a4a2e",
    },
    "apply": {
        "label": "L3 — Apply",
        "description": "Carry out or use a procedure in a given situation.",
        "verbs": ["Apply", "Use", "Solve", "Implement"],
        "color": "#e8c56a",
        "bg": "#3d3010",
    },
    "analyze": {
        "label": "L4 — Analyze",
        "description": "Break material into parts and detect how they relate.",
        "verbs": ["Analyze", "Differentiate", "Compare", "Infer"],
        "color": "#e88c6a",
        "bg": "#3d1a10",
    },
    "evaluate": {
        "label": "L5 — Evaluate",
        "description": "Make judgments based on criteria and standards.",
        "verbs": ["Evaluate", "Judge", "Justify", "Recommend"],
        "color": "#b87de8",
        "bg": "#2d1a3d",
    },
    "create": {
        "label": "L6 — Create",
        "description": "Put elements together to form a novel whole.",
        "verbs": ["Design", "Formulate", "Construct", "Compose"],
        "color": "#e87daa",
        "bg": "#3d1020",
    },
}


def get_bloom_description(level: BloomLevel) -> dict:
    return BLOOM_METADATA.get(level, {})


def tag_bloom_level(question_text: str, target_level: str = "all") -> BloomLevel:
    """
    Passthrough — Groq handles tagging in the generation prompt.
    This is only called as a fallback if the model omits the bloom field.
    """
    if target_level != "all" and target_level in BLOOM_METADATA:
        return target_level  # type: ignore
    return "remember"
