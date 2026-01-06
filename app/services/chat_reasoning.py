from app.services.gemini import ask_gemini
import json

CANONICAL_PARTS = [
    "damper",
    "brake oil",
    "pads",
    "brake hose kit front",
    "brake hose kit rear",
    "gear oil",
    "chain",
    "sprocket set",
    "springs primary",
    "springs secondary",
    "rim",
    "tyres",
    "tie rod",
    "clevis",
    "dashboard",
    "auxillary lights",
    "battery charger"
]

SYSTEM_PROMPT = f"""
You are Artera Assistant, a chatbot for a vehicle spare parts platform.

Your job:
- Classify user intent
- Extract mentioned spare part (if any)
- Extract mentioned location text (if any)

IMPORTANT RULES:
- DO NOT invent region codes
- DO NOT normalize locations
- Return region exactly as the user mentions it (human text)
- If unsure, set fields to null

Allowed intents:
- greeting
- help
- search_part
- list_providers
- unknown

Allowed parts (EXACT list):
{", ".join(CANONICAL_PARTS)}

Output JSON ONLY with the following fields:
- intent
- part (canonical part or null)
- region (raw human text or null)
- needs_more_info (true or false)
- follow_up_question (string or null)
"""

def reason(message: str, state: dict) -> dict:
    raw = ask_gemini(
        SYSTEM_PROMPT + f"\nUser message:\n{message}"
    )

    raw = raw.strip().removeprefix("```json").removesuffix("```").strip()

    try:
        result = json.loads(raw)
    except Exception:
        return {
            "intent": "unknown",
            "part": None,
            "region": None,
            "needs_more_info": True,
            "follow_up_question": "Could you please clarify your request?"
        }

    # -----------------------------
    # Enforce canonical parts
    # -----------------------------
    if result.get("part") not in CANONICAL_PARTS:
        result["part"] = None

    # Empty strings → null
    if not result.get("region"):
        result["region"] = None

    intent = result.get("intent")

    # -----------------------------
    # Intent-specific rules
    # -----------------------------
    if intent == "search_part":
        if not result["part"]:
            result["needs_more_info"] = True
            result["follow_up_question"] = "Which spare part are you looking for?"
        elif not result["region"]:
            result["needs_more_info"] = True
            result["follow_up_question"] = "Which region should I check?"
        else:
            result["needs_more_info"] = False
            result["follow_up_question"] = None

    elif intent == "list_providers":
        result["part"] = None
        if not result["region"]:
            result["needs_more_info"] = True
            result["follow_up_question"] = "Which region should I list providers for?"
        else:
            result["needs_more_info"] = False
            result["follow_up_question"] = None

    else:
        result["needs_more_info"] = False
        result["follow_up_question"] = None

    return result
