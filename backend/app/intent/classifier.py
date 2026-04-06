from __future__ import annotations

from app.llm.ollama_client import OllamaClientError, generate_response

VALID_INTENTS = {
    "info_query",
    "symptom_check",
    "action_request",
    "casual",
}
DEFAULT_INTENT = "info_query"

ACTION_HINT_TERMS = {
    "remind",
    "reminder",
    "calendar",
    "schedule",
    "book",
    "appointment",
    "set up",
}


def _looks_like_action_request(message: str) -> bool:
    text = message.lower()
    return any(term in text for term in ACTION_HINT_TERMS)


def classify_intent(message: str) -> str:
    if not message.strip():
        return DEFAULT_INTENT

    if _looks_like_action_request(message):
        return "action_request"

    prompt = (
        "Classify the user message into exactly one intent from this list:\n"
        "- info_query\n"
        "- symptom_check\n"
        "- action_request\n"
        "- casual\n\n"
        "Definitions:\n"
        "- info_query: asks for information or explanation\n"
        "- symptom_check: describes symptoms or asks if symptoms are serious\n"
        "- action_request: asks assistant to execute external action/task\n"
        "- casual: greeting, small talk, or non-medical casual chat\n\n"
        "Return ONLY the intent string.\n\n"
        f"User message: {message.strip()}"
    )

    try:
        raw = generate_response(prompt)
    except OllamaClientError:
        return DEFAULT_INTENT

    intent = raw.strip().lower().splitlines()[0].strip()
    return intent if intent in VALID_INTENTS else DEFAULT_INTENT
