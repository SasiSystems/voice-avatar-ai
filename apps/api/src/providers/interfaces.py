from collections.abc import AsyncIterator, Sequence
from typing import Protocol

from core.contracts import AudioSynthesis, ChatMessage, TranscriptResult


class SpeechToTextProvider(Protocol):
    async def transcribe(self, audio: bytes, *, sample_rate_hz: int) -> TranscriptResult: ...


class LanguageModelProvider(Protocol):
    def stream_reply(
        self, messages: Sequence[ChatMessage], *, persona_id: str
    ) -> AsyncIterator[str]: ...


class TextToSpeechProvider(Protocol):
    async def synthesize(self, text: str, *, voice_id: str) -> AudioSynthesis: ...