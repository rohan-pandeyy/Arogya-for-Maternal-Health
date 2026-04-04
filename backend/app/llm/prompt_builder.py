from __future__ import annotations

from app.models.db_models import Message

SYSTEM_INSTRUCTION = (
    "You are a maternal health assistant. Provide clear, supportive, and safe guidance. "
    "If symptoms appear urgent or dangerous, advise immediate medical care. "
    "Do not claim diagnosis certainty. Keep responses concise and practical. "
    "Keep responses concise and practical."
)

MAX_RECENT_MESSAGE_CHARS = 280
MAX_CHUNK_CHARS = 420
FALLBACK_SNIPPET = "I am having trouble generating a detailed response right now"


def _format_recent_messages(recent_messages: list[Message]) -> str:
    if not recent_messages:
        return "(no previous messages)"

    lines: list[str] = []
    for message in recent_messages:
        sender = message.sender.value.upper()
        content = message.content.strip().replace("\n", " ")

        # Avoid feeding fallback boilerplate back into the model to prevent repetition loops.
        if sender == "AI" and FALLBACK_SNIPPET in content:
            continue

        content = content[:MAX_RECENT_MESSAGE_CHARS]
        lines.append(f"- {sender}: {content}")

    return "\n".join(lines) if lines else "(no previous messages)"


def _format_chunks(retrieved_chunks: list[str]) -> str:
    if not retrieved_chunks:
        return "(no retrieved knowledge chunks)"

    lines = [f"- {chunk.strip()[:MAX_CHUNK_CHARS]}" for chunk in retrieved_chunks if chunk.strip()]
    return "\n".join(lines) if lines else "(no retrieved knowledge chunks)"


def build_prompt(
    user_message: str,
    memory: str,
    retrieved_chunks: list[str],
    recent_messages: list[Message],
    user_profile: dict,
    intent: str,
) -> str:
    memory_text = memory.strip() if memory and memory.strip() else "(no memory summary yet)"
    profile = user_profile or {}
    profile_stage = profile.get("pregnancy_stage") or "unknown"
    profile_weeks = profile.get("weeks_pregnant")
    profile_symptoms = profile.get("symptoms") or []
    symptoms_text = ", ".join(profile_symptoms) if profile_symptoms else "none recorded"
    weeks_text = str(profile_weeks) if isinstance(profile_weeks, int) else "unknown"

    base_profile_block = (
        "USER PROFILE:\n"
        f"- pregnancy_stage: {profile_stage}\n"
        f"- weeks_pregnant: {weeks_text}\n"
        f"- symptoms: {symptoms_text}\n\n"
    )

    if intent == "casual":
        return (
            f"SYSTEM INSTRUCTION:\n{SYSTEM_INSTRUCTION} "
            "Respond naturally and warmly for casual conversation.\n\n"
            f"{base_profile_block}"
            f"RECENT CONVERSATION:\n{_format_recent_messages(recent_messages)}\n\n"
            f"CURRENT USER MESSAGE:\n{user_message.strip()}\n\n"
            "ASSISTANT RESPONSE:"
        )

    safety_instruction = ""
    if intent == "symptom_check":
        safety_instruction = (
            "For symptom checks: avoid diagnosis certainty, "
            "suggest consulting a doctor when needed, and escalate urgent signs. "
        )

    return (
        f"SYSTEM INSTRUCTION:\n{SYSTEM_INSTRUCTION} "
        "Only answer using the provided context. If unsure, say you don't know. "
        f"{safety_instruction}\n\n"
        f"{base_profile_block}"
        f"CONVERSATION MEMORY SUMMARY:\n{memory_text}\n\n"
        f"RETRIEVED KNOWLEDGE CHUNKS:\n{_format_chunks(retrieved_chunks)}\n\n"
        f"RECENT CONVERSATION:\n{_format_recent_messages(recent_messages)}\n\n"
        f"CURRENT USER MESSAGE:\n{user_message.strip()}\n\n"
        "ASSISTANT RESPONSE:"
    )
