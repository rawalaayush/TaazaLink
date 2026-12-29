"""Hindi/Hinglish free-text entry parser.

Default path is a rule-based parser that works fully offline. If a
GEMINI_API_KEY environment variable is present, an optional Gemini path is
attempted first and clearly labelled in the UI; it is never required and any
failure falls back to the rule-based parser.

Examples it understands:
  Supply: "Mere paas 200 kg tamatar hai, Dadri se, kal toda tha,
           18 rupay kilo, achhi quality"
  Supply: "2 quintal tamatar bechna hai Kasna mein, aaj toda, grade A, 20 rs/kg"
  Demand: "Mujhe 100 kg tamatar chahiye Pari Chowk par, kal tak,
           25 rupay se zyada nahi, grade B ya upar"
"""

from __future__ import annotations

import json
import os
import re
import urllib.request

from data import LOCATIONS

LOCATION_ALIASES = {name.lower(): name for name in LOCATIONS}
LOCATION_ALIASES.update({"pari chowk": "Pari Chowk", "alpha": "Alpha 1",
                         "beta": "Beta 1", "sector 62": "Noida Sector 62",
                         "noida": "Noida Sector 62"})


def _find_location(text: str):
    for alias in sorted(LOCATION_ALIASES, key=len, reverse=True):
        if alias in text:
            return LOCATION_ALIASES[alias]
    return None


def _find_quantity(text: str):
    m = re.search(r"(\d+(?:\.\d+)?)\s*(quintal|kuntal)", text)
    if m:
        return float(m.group(1)) * 100
    m = re.search(r"(\d+(?:\.\d+)?)\s*(kg|kilo|kilogram)", text)
    if m:
        return float(m.group(1))
    return None


def _find_price(text: str):
    patterns = [r"(?:rs\.?|₹|rupay|rupees?)\s*(\d+(?:\.\d+)?)",
                r"(\d+(?:\.\d+)?)\s*(?:rs\.?|₹|rupay|rupees?)",
                r"(\d+(?:\.\d+)?)\s*/\s*kg"]
    for p in patterns:
        m = re.search(p, text)
        if m:
            return float(m.group(1))
    return None


def _find_quality(text: str):
    m = re.search(r"grade\s*([abc])", text)
    if m:
        return m.group(1).upper()
    if any(w in text for w in ("achhi", "achha", "badhiya", "best", "premium")):
        return "A"
    if any(w in text for w in ("medium", "normal", "theek")):
        return "B"
    if any(w in text for w in ("chhota", "chota", "small size")):
        return "C"
    return None


def parse_entry(text: str) -> dict:
    """Rule-based offline parser. Returns structured fields + what is missing.
    The UI must show these for human confirmation before saving."""
    t = " " + text.lower().strip() + " "
    demand_words = ("chahiye", "chaahiye", "need", "want to buy", "kharidna")
    supply_words = ("bechna", "mere paas", "mere pas", "sell", "toda", "fasal")
    is_demand = any(w in t for w in demand_words)
    is_supply = any(w in t for w in supply_words)
    kind = "demand" if is_demand and not is_supply else "supply"

    result = {"kind": kind, "qty_kg": _find_quantity(t),
              "price_per_kg": _find_price(t), "location": _find_location(t),
              "quality_grade": _find_quality(t), "parser": "rule-based (offline)"}

    if kind == "supply":
        m = re.search(r"(\d+(?:\.\d+)?)\s*(?:ghante|hours?|hrs?)\s*(?:pehle|ago)", t)
        if m:
            result["harvested_hours_ago"] = float(m.group(1))
        elif "parso" in t:
            result["harvested_hours_ago"] = 48.0
        elif "kal" in t:
            result["harvested_hours_ago"] = 24.0
        elif "aaj" in t:
            result["harvested_hours_ago"] = 3.0
        else:
            result["harvested_hours_ago"] = None
    else:
        m = re.search(r"(\d+(?:\.\d+)?)\s*(?:ghante|hours?|hrs?)", t)
        if m:
            result["needed_within_hours"] = float(m.group(1))
        elif "parso" in t:
            result["needed_within_hours"] = 48.0
        elif "kal" in t:
            result["needed_within_hours"] = 24.0
        elif "shaam" in t or "aaj" in t:
            result["needed_within_hours"] = 8.0
        else:
            result["needed_within_hours"] = None

    required = ["qty_kg", "price_per_kg", "location", "quality_grade",
                "harvested_hours_ago" if kind == "supply" else "needed_within_hours"]
    result["missing"] = [f for f in required if result.get(f) is None]
    result["confidence"] = "High" if not result["missing"] else \
        "Medium" if len(result["missing"]) <= 2 else "Low"
    return result


def gemini_available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY"))


def parse_entry_optional_gemini(text: str) -> dict:
    """Optional Gemini path, only when GEMINI_API_KEY is set. Any failure
    falls back to the offline rule-based parser. Never required."""
    if not gemini_available():
        return parse_entry(text)
    try:
        prompt = (
            "Extract fields from this Hindi/Hinglish tomato market entry. "
            "Reply with ONLY a JSON object with keys: kind (supply/demand), "
            "qty_kg, price_per_kg, location (one of "
            + ", ".join(LOCATIONS) + "), quality_grade (A/B/C), "
            "harvested_hours_ago, needed_within_hours. Use null when unknown.\n"
            f"Entry: {text}")
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models/"
            "gemini-2.0-flash:generateContent",
            data=body, headers={"Content-Type": "application/json",
                                "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read())
        raw = payload["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
        parsed["parser"] = "Gemini API (optional)"
        required = ["qty_kg", "price_per_kg", "location", "quality_grade"]
        parsed["missing"] = [f for f in required if parsed.get(f) is None]
        parsed["confidence"] = "High" if not parsed["missing"] else "Medium"
        return parsed
    except Exception:
        fallback = parse_entry(text)
        fallback["parser"] = "rule-based (offline; Gemini path failed)"
        return fallback
