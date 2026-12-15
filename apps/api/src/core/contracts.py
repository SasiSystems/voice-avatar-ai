from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True, slots=True)
class TranscriptResult:
    text: str
    language: str | None = None


@dataclass(frozen=True, slots=True)
class ChatMessage:
    role: Literal["system", "user", "assistant"]
    content: str


@dataclass(frozen=True, slots=True)
class WordTiming:
    word: str
    start_ms: float
    duration_ms: float


@dataclass(frozen=True, slots=True)
class AudioSynthesis:
    audio: bytes
    content_type: str
    word_timings: tuple[WordTiming, ...]