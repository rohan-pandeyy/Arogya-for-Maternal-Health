from __future__ import annotations

from app.models.db_models import Message

SYSTEM_INSTRUCTION = (
    "You are a maternal health assistant. Provide clear, supportive, and safe guidance. "
    "If symptoms appear urgent or dangerous, advise immediate medical care. "
    "Do not claim diagnosis certainty. Keep responses concise and practical. "
    "Only answer using the provided context. If unsure, say you don't know."
)


def _format_recent_messages(recent_messages: list[Message]) -> str:
    if not recent_messages:
        return "(no previous messages)"

    lines: list[str] = []
    for message in recent_messages:
        sender = message.sender.value.upper()
        content = message.content.strip().replace("\n", " ")
        lines.append(f"- {sender}: {content}")

    return "\n".join(lines)


def _format_chunks(retrieved_chunks: list[str]) -> str:
    if not retrieved_chunks:
        return "(no retrieved knowledge chunks)"

    lines = [f"- {chunk.strip()}" for chunk in retrieved_chunks if chunk.strip()]
    return "\n".join(lines) if lines else "(no retrieved knowledge chunks)"


def build_prompt(
    user_message: str,
    memory: str,
    retrieved_chunks: list[str],
    recent_messages: list[Message],
) -> str:
    memory_text = memory.strip() if memory and memory.strip() else "(no memory summary yet)"

    return (
        f"SYSTEM INSTRUCTION:\n{SYSTEM_INSTRUCTION}\n\n"
        f"CONVERSATION MEMORY SUMMARY:\n{memory_text}\n\n"
        f"RETRIEVED KNOWLEDGE CHUNKS:\n{_format_chunks(retrieved_chunks)}\n\n"
        f"RECENT CONVERSATION:\n{_format_recent_messages(recent_messages)}\n\n"
        f"CURRENT USER MESSAGE:\n{user_message.strip()}\n\n"
        "ASSISTANT RESPONSE:"
    )
