from __future__ import annotations


def format_action_result(result: dict) -> str:
    status = str(result.get("status", "")).lower()
    action = str(result.get("action", "")).lower()

    if status == "success" and action == "book_appointment":
        appointment = result.get("appointment") if isinstance(result.get("appointment"), dict) else {}
        date = appointment.get("date", "Unknown date")
        time = appointment.get("time", "Unknown time")
        doctor = appointment.get("doctor", "doctor")
        booking_reference = result.get("booking_reference", "N/A")
        return (
            f"Your appointment is booked for {date} at {time} with {doctor}. "
            f"Reference: {booking_reference}."
        )

    if status == "success" and action == "create_reminder":
        events = result.get("events") if isinstance(result.get("events"), list) else []
        created_count = int(result.get("created_count") or (len(events) if events else 1))

        if created_count > 1 and events:
            lines = [f"Created {created_count} reminders:"]
            for event in events[:7]:
                if isinstance(event, dict):
                    when = event.get("datetime", "")
                    lines.append(f"- {when}")
            if created_count > 7:
                lines.append(f"- ...and {created_count - 7} more")
            return "\n".join(lines)

        event = result.get("event") if isinstance(result.get("event"), dict) else {}
        title = event.get("title", "your reminder")
        when = event.get("datetime", "the requested time")
        event_link = result.get("event_link", "")
        base = f"Your reminder '{title}' is set for {when}."
        if isinstance(event_link, str) and event_link.strip():
            return f"{base} View it here: {event_link.strip()}"
        return base

    if action == "create_reminder" and bool(result.get("requires_google_auth")):
        auth_url = result.get("auth_url")
        if isinstance(auth_url, str) and auth_url.strip():
            return (
                "Please connect your Google account first, then retry your reminder request. "
                f"Connect here: {auth_url.strip()}"
            )
        return "Please connect your Google account first, then retry your reminder request."

    message = result.get("message")
    if isinstance(message, str) and message.strip():
        return message.strip()

    return "I could not complete that action right now, but I can still help with guidance."
