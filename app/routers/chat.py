from fastapi import APIRouter
from pydantic import BaseModel
import uuid
from app.services.chat_response import CONTACT_FOOTER

from app.services.chat_state import get_state, update_state
from app.services.chat_reasoning import reason
from app.services.inventory_query import find_part, normalize_region
from app.services.provider_query import find_providers
from app.services.chat_response import (
    format_inventory_response,
    format_provider_response
)

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None

@router.post("")
def chat(payload: ChatRequest):
    session_id = payload.session_id or str(uuid.uuid4())
    state = get_state(session_id)

    # Auto greet (already working)
    if not state.get("greeted"):
        state["greeted"] = True
        update_state(session_id, greeted=True)
        return {
            "session_id": session_id,
            "reply": (
                "Hi 👋 I’m <b>Artera Assistant</b>.<br><br>"
                "I can help you check spare part availability or "
                "find service providers by region.<br><br>"
                "Try: <i>tyres in Mumbai</i>"
            )
        }

    reasoning = reason(payload.message, state)

    raw_region = reasoning.get("region")
    final_part = reasoning.get("part") or state.get("part")
    intent = reasoning.get("intent") or state.get("intent")

    # ✅ FIXED REGION LOGIC
    if raw_region is None:
        final_region = state.get("region")
    else:
        final_region = normalize_region(raw_region)

    update_state(
        session_id,
        intent=intent,
        part=final_part,
        region=final_region
    )

    # 🚫 User mentioned unsupported region

    if raw_region is not None and final_region is None:
        return {
        "session_id": session_id,
        "reply": (
            f"""
            <div class="inventory-response">
              <div class="title">Service not available</div>
              <div class="muted">
                We currently do not have service coverage in
                <b>{raw_region.title()}</b>.
              </div>
              {CONTACT_FOOTER}
            </div>
            """
        )
    }

    if reasoning.get("needs_more_info"):
        return {
            "session_id": session_id,
            "reply": reasoning.get("follow_up_question")
        }

    if intent == "list_providers":
        providers = find_providers(final_region)
        return {
            "session_id": session_id,
            "reply": format_provider_response(providers, final_region)
        }

    if intent == "search_part":
        rows = find_part(final_part, final_region)
        return {
            "session_id": session_id,
            "reply": format_inventory_response(rows, final_part, final_region)
        }

    return {
        "session_id": session_id,
        "reply": "I didn’t quite get that. Could you rephrase?"
    }
