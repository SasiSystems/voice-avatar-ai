import asyncio
from collections.abc import AsyncIterator

from core.contracts import ChatMessage
from providers.interfaces import (
    LanguageModelProvider,
    SpeechToTextProvider,
    TextToSpeechProvider,
)

from tests.fakes import FakeLanguageModel, FakeSpeechToText, FakeTextToSpeech


def test_fake_providers_implement_typed_contracts() -> None:
    stt: SpeechToTextProvider = FakeSpeechToText()
    llm: LanguageModelProvider = FakeLanguageModel()
    tts: TextToSpeechProvider = FakeTextToSpeech()

    transcript = asyncio.run(stt.transcribe(b"audio", sample_rate_hz=16_000))
    chunks = asyncio.run(
        collect_chunks(
            llm.stream_reply(
                [ChatMessage(role="user", content=transcript.text)],
                persona_id="demo",
            )
        )
    )
    synthesis = asyncio.run(tts.synthesize("Test reply.", voice_id="voice-a"))

    assert transcript.text == "test transcript"
    assert "".join(chunks) == "Test reply."
    assert synthesis.content_type == "audio/wav"
    assert synthesis.word_timings[0].duration_ms == 100.0


async def collect_chunks(chunks: AsyncIterator[str]) -> list[str]:
    return [chunk async for chunk in chunks]