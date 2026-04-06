# Text-to-Speech (TTS)

## Overview

The TTS subsystem converts AI response text into spoken audio for Telegram voice replies. It uses a pluggable provider architecture — the active backend is selected at runtime via the `TTS_PROVIDER` environment variable, and failures automatically fall back to the local offline provider.

## Architecture

```
Telegram Handler
      │
      ▼
  TTSManager                     ← reads TTS_PROVIDER env var
      │
      ├── TTS_PROVIDER=elevenlabs ──► ElevenLabsTTS (cloud API)
      │                                     │
      │                                on failure
      │                                     │
      └── TTS_PROVIDER=coqui ──────► CoquiTTS (local/offline)
```

### Key Files

| File | Purpose |
|------|---------|
| `app/voice/tts/base.py` | `TTSProvider` abstract base class and `TTSError` exception |
| `app/voice/tts/elevenlabs_tts.py` | ElevenLabs cloud provider |
| `app/voice/tts/coqui_tts.py` | Local pyttsx3-based provider (offline, zero-config) |
| `app/voice/tts/manager.py` | Provider selection, instantiation, and fallback logic |

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TTS_PROVIDER` | No | `coqui` | Active TTS backend: `"elevenlabs"` or `"coqui"` |
| `ELEVENLABS_API_KEY` | If ElevenLabs | — | ElevenLabs API secret key |
| `ELEVENLABS_VOICE_ID` | No | `21m00Tcm4TlvDq8ikWAM` | Voice preset ID (default: Rachel) |
| `ELEVENLABS_MODEL_ID` | No | `eleven_monolingual_v1` | Model to use for synthesis |
| `TTS_VOICE_NAME` | No | — | Voice name hint for the Coqui/pyttsx3 engine |
| `TTS_RATE` | No | `175` | Speech rate (words per minute) for Coqui |

### Minimal Setup (offline)

No additional config needed — Coqui works out of the box:

```env
TTS_PROVIDER=coqui
```

### ElevenLabs Setup

```env
TTS_PROVIDER=elevenlabs
ELEVENLABS_API_KEY=sk-your-key-here
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
ELEVENLABS_MODEL_ID=eleven_monolingual_v1
```

## Fallback Behavior

1. The manager attempts synthesis with the configured primary provider.
2. If the primary provider raises `TTSError`, the manager retries with `CoquiTTS`.
3. If Coqui also fails, `TTSError` propagates to the caller.
4. The Telegram handler catches `TTSError` and sends the response as plain text instead.

This means voice replies always work as long as at least the local pyttsx3 engine is functional — an ElevenLabs API outage will silently degrade to the local engine.

## Adding a New Provider

1. Create `app/voice/tts/my_provider.py`:

```python
from app.voice.tts.base import TTSError, TTSProvider

class MyProviderTTS(TTSProvider):
    def generate(self, text: str) -> str:
        # synthesise text, save to a temp file, return the path
        ...
```

2. Register it in `app/voice/tts/manager.py`:

```python
_PROVIDER_REGISTRY: Dict[str, str] = {
    "elevenlabs": "app.voice.tts.elevenlabs_tts.ElevenLabsTTS",
    "coqui": "app.voice.tts.coqui_tts.CoquiTTS",
    "my_provider": "app.voice.tts.my_provider.MyProviderTTS",  # ← add
}
```

3. Set `TTS_PROVIDER=my_provider` in `.env`.

No changes to the Telegram handler or chat pipeline are needed.
