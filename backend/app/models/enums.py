from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    HOSPITAL = "hospital"
    DOCTOR = "doctor"
    PATIENT = "patient"


class ConversationStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"


class MessageSender(str, Enum):
    USER = "user"
    AI = "ai"
    DOCTOR = "doctor"
