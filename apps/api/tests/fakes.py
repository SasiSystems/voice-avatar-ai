from collections.abc import AsyncIterator, Sequence

from core.contracts import AudioSynthesis, ChatMessage, TranscriptResult, WordTiming


class FakeSpeechToText:
    async def transcribe(self, audio: bytes, *, sample_rate_hz: int) -> TranscriptResult:
        if not audio or sample_rate_hz <= 0:
            raise ValueError("audio and a positive sample rate are required")
        return TranscriptResult(text="test transcript", language="en")


class FakeLanguageModel:
    def stream_reply(
        self, messages: Sequence[ChatMessage], *, persona_id: str
    ) -> AsyncIterator[str]:
        async def chunks() -> AsyncIterator[str]:
            if not messages or not persona_id:
                raise ValueError("messages and persona_id are required")
            yield "Test"
            yield " reply."

        return chunks()


class FakeTextToSpeech:
    async def synthesize(self, text: str, *, voice_id: str) -> AudioSynthesis:
        if not text or not voice_id:
            raise ValueError("text and voice_id are required")
        return AudioSynthesis(
            audio=b"test-audio",
            content_type="audio/wav",
            word_timings=(WordTiming(word=text, start_ms=0.0, duration_ms=100.0),),
        )