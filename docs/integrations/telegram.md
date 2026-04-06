# Telegram Integration

## Requirements

- Valid Telegram bot token (`TELEGRAM_BOT_TOKEN`)
- Public HTTPS URL to local backend (for local dev use ngrok)

## Local Setup with ngrok

1. Start backend on port 8000.
2. Start tunnel:

```powershell
ngrok http 8000
```

3. Set webhook:

```powershell
curl.exe -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" -d "url=https://<YOUR_NGROK_HOST>/api/v1/integrations/telegram/webhook"
```

If using webhook secret token:

```powershell
curl.exe -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" -d "url=https://<YOUR_NGROK_HOST>/api/v1/integrations/telegram/webhook" -d "secret_token=<YOUR_SECRET>"
```

## Verify Webhook

```powershell
curl.exe "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getWebhookInfo"
```

## Behavior Details

- `/start` command:
  - not persisted in conversation history
  - returns random static welcome message
- Other messages:
  - processed by LLM via chat pipeline
  - persisted to DB as normal
- Voice messages:
  - downloaded and transcribed via Whisper (STT)
  - transcription processed through chat pipeline
  - response converted to audio via the pluggable TTS system (see `integrations/tts.md`)
  - if TTS fails, the text response is sent as a plain message

## Relevant Tables

- `telegram_user_mappings`
- `telegram_conversation_mappings`
- `messages`

## Common Pitfall

Telegram cannot call `localhost` directly. Always use a public HTTPS URL for webhooks.
