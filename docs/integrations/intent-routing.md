# Intent Routing Integration

## Purpose

Classify incoming chat messages into predefined intents and route processing behavior accordingly.

## Intents

The classifier returns one of:

- `info_query`
- `symptom_check`
- `action_request`
- `casual`

Default fallback intent:

- `info_query` (used when classification output is invalid or classification fails)

## Components

- Classifier: `app/intent/classifier.py`
- Prompt adaptation: `app/llm/prompt_builder.py`
- Route execution: `app/services/chat_pipeline.py`

## Classification Strategy

- Uses existing Ollama text generation interface.
- Prompt asks model to return only one intent string.
- Output normalization:
  - lowercase
  - trim whitespace
- Validation:
  - non-matching values are replaced by `info_query`.

## Runtime Routing Rules

### `info_query`

- Uses retrieval (`retrieve_chunks`) + LLM response generation.

### `symptom_check`

- Uses retrieval (`retrieve_chunks`) + LLM response generation.
- Prompt includes additional safety instruction:
  - avoid diagnosis certainty
  - suggest consulting a doctor when needed
  - escalate urgent signs

### `action_request`

- Returns a static placeholder response.
- External action execution is intentionally deferred.

### `casual`

- Skips retrieval.
- Uses a simplified prompt with conversational tone.

## Metadata and Logging

- Pipeline logs:
  - detected `intent`
  - original `message`
  - `confidence` (currently unavailable, logged as null)
- Response metadata includes detected `intent`.
- Agent action input includes detected `intent`.

## Quick Verification

From `backend/`:

```powershell
python -c "from app.db.session import SessionLocal; from app.models.schemas import ChatInput; from app.services.chat_pipeline import process_chat; db=SessionLocal(); samples=['What is folic acid for?','I am having headache and bleeding today','Please book me an appointment for tomorrow','Hey there!'];
for m in samples:
 out=process_chat(db, ChatInput(user_id='intent-test@example.com', message=m, source='web')); print('msg=', m); print('intent=', out.metadata.get('intent')); print('retrieved=', out.metadata.get('retrieved_chunks')); print('resp=', out.response_text[:120]); print('---');
db.close()"
```

Expected behavior:

- informational and symptom messages classify to retrieval-enabled routes
- action requests return placeholder response
- casual messages classify to simplified non-retrieval route
