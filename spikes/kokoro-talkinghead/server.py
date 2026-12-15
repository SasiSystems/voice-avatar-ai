from __future__ import annotations

import base64
import io
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import numpy as np
import soundfile as sf
from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.staticfiles import StaticFiles
from kokoro import KPipeline
from pydantic import BaseModel, Field

SAMPLE_RATE = 24_000
VOICE = Literal["af_heart", "af_bella", "am_michael"]
WEB_DIR = Path(__file__).parent / "web"
pipeline: KPipeline | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global pipeline
    pipeline = await run_in_threadpool(KPipeline, lang_code="a")
    yield
    pipeline = None


app = FastAPI(title="Kokoro + TalkingHead spike", lifespan=lifespan)


class SynthesisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=300)
    voice: VOICE = "af_heart"


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ready" if pipeline is not None else "loading"}


@app.post("/api/synthesize")
async def synthesize(request: SynthesisRequest) -> dict[str, object]:
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Kokoro is still loading")
    try:
        return await run_in_threadpool(_synthesize, request.text, request.voice)
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Kokoro synthesis failed") from exc


def _synthesize(text: str, voice: VOICE) -> dict[str, object]:
    if pipeline is None:
        raise RuntimeError("Kokoro pipeline is not initialized")

    chunks: list[np.ndarray] = []
    timings: list[dict[str, float | str]] = []
    offset_seconds = 0.0
    for result in pipeline(text, voice=voice):
        audio = result.audio.detach().cpu().numpy().astype(np.float32, copy=False)
        chunks.append(audio)
        # Kokoro's duration predictor assigns start/end seconds to each token.
        # Shift times by the chunk offset to align them with the combined audio.
        for token in result.tokens or []:
            word = token.text.strip()
            start, end = token.start_ts, token.end_ts
            if not word or not any(char.isalnum() for char in word):
                continue
            if start is None or end is None or end <= start:
                continue
            timings.append({
                "word": word,
                "start_ms": round((offset_seconds + float(start)) * 1000, 1),
                "duration_ms": round((float(end) - float(start)) * 1000, 1),
            })
        offset_seconds += len(audio) / SAMPLE_RATE

    if not chunks:
        raise ValueError("Kokoro returned no audio")
    waveform = np.concatenate(chunks)
    wav_buffer = io.BytesIO()
    sf.write(wav_buffer, waveform, SAMPLE_RATE, format="WAV", subtype="PCM_16")
    return {
        "sample_rate": SAMPLE_RATE,
        "duration_ms": round(len(waveform) * 1000 / SAMPLE_RATE, 1),
        "wav_base64": base64.b64encode(wav_buffer.getvalue()).decode("ascii"),
        "timings": timings,
    }


app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
