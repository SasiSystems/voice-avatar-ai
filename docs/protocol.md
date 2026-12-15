# WebSocket protocol v1

Status: specification only. No WebSocket handler is present in Phase 1.

## Envelope and identifiers

Every JSON message has version 1, a type, and a payload. Session and turn identifiers are present only after they are assigned:

~~~json
{
  "version": 1,
  "type": "session.ready",
  "session_id": "server-issued-id",
  "payload": {"limits": {}}
}
~~~

The client starts with <code>session.start</code> and no identifiers. The server returns a unique <code>session_id</code>. Every later message carries that session id. The server assigns a monotonically increasing integer <code>turn_id</code> in <code>turn.accepted</code>; the client includes it on subsequent audio frames and cancellation. Session-level messages omit <code>turn_id</code>. Unknown fields and unsupported protocol versions are rejected.

## Client messages

| Type | Required identifiers | Payload | Meaning |
| --- | --- | --- | --- |
| <code>session.start</code> | none | <code>{}</code> | Request a session; server applies origin, rate, and concurrency checks. |
| <code>turn.start</code> | session | <code>{"mode":"push_to_talk"}</code> or <code>{"mode":"hands_free"}</code> | Open a microphone turn. |
| <code>audio.input.chunk</code> | session and turn | <code>{"sequence":0,"encoding":"pcm_s16le","sample_rate_hz":16000,"channels":1,"data":"..."}</code> | Send one base64 audio frame; sequence numbers increase by one. |
| <code>audio.end</code> | session and turn | <code>{"last_sequence":12}</code> | Mark the end of microphone input. |
| <code>text.submit</code> | session | <code>{"text":"..."}</code> | Submit a bounded text turn; server assigns the turn id in its acknowledgement. |
| <code>turn.cancel</code> | session and turn | <code>{"reason":"user_interrupt"}</code> | Cancel current generation and synthesis; flush client audio for that turn. |
| <code>session.end</code> | session | <code>{}</code> | Close the session and discard remaining turn state. |

Audio uses mono PCM signed 16-bit little-endian at 16 kHz. A frame is at most 64 KiB decoded. One turn is capped at 10 MiB and 30 seconds; one session is capped at 10 minutes. Text is UTF-8 and capped at 8,000 characters.

## Server messages

| Type | Required identifiers | Payload | Meaning |
| --- | --- | --- | --- |
| <code>session.ready</code> | session | <code>{"limits":{...}}</code> | Session accepted with effective limits. |
| <code>turn.accepted</code> | session and turn | <code>{}</code> | Turn opened and assigned its id. |
| <code>transcript.partial</code> | session and turn | <code>{"text":"..."}</code> | Interim recognition result. |
| <code>transcript.final</code> | session and turn | <code>{"text":"..."}</code> | Final user transcript. |
| <code>reply.delta</code> | session and turn | <code>{"text":"..."}</code> | LLM text delta. |
| <code>audio.output.chunk</code> | session and turn | <code>{"sequence":0,"codec":"wav","sample_rate_hz":24000,"data":"...","words":[...]}</code> | Synthesized sentence audio and word timing offsets relative to this chunk. |
| <code>turn.cancelled</code> | session and turn | <code>{"reason":"user_interrupt"}</code> | Current turn tasks are canceled and the client has flushed its audio queue. |
| <code>turn.done</code> | session and turn | <code>{"reason":"complete"}</code> | All output for the turn is complete. |
| <code>error</code> | session when available | <code>{"code":"server_busy","retryable":true}</code> | Stable public error code without provider secrets or stack traces. |
| <code>metrics</code> | session and turn | <code>{"end_of_speech_to_first_audio_ms":123}</code> | Timing data for the current turn. |

## Ordering and interruption

For spoken input, <code>transcript.final</code> precedes reply output. The server may interleave <code>reply.delta</code> and <code>audio.output.chunk</code> as sentences become ready; it does not wait for the full LLM response before starting sentence TTS. For text input, the submitted text is echoed as <code>transcript.final</code> before the reply.

A cancel invalidates the current turn immediately. The browser discards queued audio for that turn and any later chunk whose turn id does not match the active turn. The server cancels LLM and TTS tasks, then sends <code>turn.cancelled</code>. It sends no more output for that turn.

## Limits and transport rules

- WebSocket origin must match the configured allowlist. Each IP can start at most 10 sessions per minute; total concurrent sessions are capped at 50 by default.
- A JSON frame is limited to 96 KiB encoded. Decoded audio per frame is limited to 64 KiB; aggregate audio and turn limits above also apply.
- Session duration is capped at 10 minutes. Idle sessions close after 60 seconds. Transport ping/pong frames keep active connections alive.
- No audio is written to disk. Transcript payloads are not logged by default. A dropped connection cancels active work; sessions do not resume.
- Invalid messages close with policy code 1008. Capacity exhaustion returns <code>server_busy</code> before close. Other public errors use stable codes such as <code>provider_timeout</code>, <code>turn_too_large</code>, and <code>session_expired</code>.
- These are initial defaults to enforce in code and tune only with observed capture sizes and load tests.