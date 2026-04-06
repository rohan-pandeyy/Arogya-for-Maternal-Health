"""Pluggable TTS subsystem with runtime provider switching."""

from app.voice.tts.manager import TTSManager, tts_manager

__all__ = ["TTSManager", "tts_manager"]
