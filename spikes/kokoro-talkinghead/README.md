# Kokoro + TalkingHead lip-sync spike

This isolated CPU spike tests whether Kokoro word timing can drive TalkingHead visemes.

## Run on Windows

From the repository root in PowerShell:

```powershell
uv python install 3.12
uv sync --project spikes/kokoro-talkinghead
uv run --project spikes/kokoro-talkinghead uvicorn server:app --app-dir spikes/kokoro-talkinghead --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. On first startup the model and voice files download from Hugging Face. Python is pinned to 3.12; the project installs CPU-only PyTorch and does not change the system Python. The browser loads TalkingHead 1.8.2 and Three.js 0.186.0 from jsDelivr.

## Timing path

1. Kokoro's duration predictor estimates durations for each phoneme.
2. The English pipeline combines those values into token `start_ts` and `end_ts` times in seconds.
3. The API shifts times by each audio chunk's offset and converts them to `word`, `start_ms`, and `duration_ms`.
4. The browser passes those arrays as `words`, `wtimes`, and `wdurations` to `TalkingHead.speakAudio()`, whose English module maps timed words to visemes.

The timing panel shows the actual values passed into TalkingHead. They are model-predicted timings, not forced alignment.

## License notes

- Kokoro inference package `kokoro==0.9.4`: Apache-2.0.
- Kokoro-82M weights and voices from `hexgrad/Kokoro-82M`: Apache-2.0.
- TalkingHead `@met4citizen/talkinghead==1.8.2`: MIT.
- Three.js `three==0.186.0`: MIT.
- Avatar `avatars/mpfb.glb` from TalkingHead: CC0 according to the upstream repository README.
