# Architecture

## Request path

The planned voice path is:

Microphone → WebSocket transport → server VAD → STT → streaming LLM → sentence chunker → TTS → audio plus timing events → browser playback and TalkingHead lip sync.

The browser owns the 3D avatar renderer. The server owns inference orchestration and provider credentials. Text input follows the same LLM, chunking, and TTS path without microphone capture.

## Boundaries

- STT, LLM, and TTS are typed async provider interfaces in <code>apps/api/src/providers/interfaces.py</code>. Their fake implementations live in tests only.
- VAD, STT, LLM, and TTS inference must run outside the event loop. Models load once during application startup.
- Pipeline stages communicate through bounded queues. Sentence audio is synthesized as soon as a complete sentence is available; the implementation must not wait for the full reply.
- Every event and audio chunk carries a session and turn identifier. A newer turn invalidates queued output from an older turn.
- Canceling a turn cancels LLM and TTS work and asks the browser to flush queued audio.

## Privacy and operational limits

- Audio is not stored. Transcript logging is disabled by default.
- Secrets remain server-side in environment variables and must never appear in logs or browser bundles.
- The service validates all messages, rejects unexpected origins, caps audio, turn, session, and concurrency, and applies per-IP rate limits.
- Daily LLM spend limits are configured at the provider or deployment layer before public exposure.
- Each limit must have an explicit setting and a tested rejection path before the related live feature ships.

## Phase 1 implementation boundary

The foundation currently provides the HTTP health endpoint, typed settings, provider contracts, and fake providers used by tests. It does not implement WebSocket handlers, inference, model downloads, audio transport, or conversation behavior. Protocol v1 is specified in <code>docs/protocol.md</code> before any handler is added.