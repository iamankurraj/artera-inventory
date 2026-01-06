
chat_sessions = {}

def get_state(session_id: str) -> dict:
    if session_id not in chat_sessions:
        chat_sessions[session_id] = {
            "intent": None,
            "part": None,
            "region": None,
            "greeted": False   # ✅ NEW FLAG
        }
    return chat_sessions[session_id]


def update_state(session_id: str, **kwargs):
    state = get_state(session_id)
    for k, v in kwargs.items():
        state[k] = v
