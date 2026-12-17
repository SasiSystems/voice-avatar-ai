# Warm CPU TTS benchmark

Measured: 2026-12-17 on the local Windows host. This is a TTS-stage benchmark; it is not an end-to-end voice-turn measurement.

## Machine and configuration

- CPU: Intel(R) Core(TM) 5 120U, 12 logical processors; no GPU.
- Runtime: Python 3.12.11 in the spike virtual environment; the system Python was not changed.
- Inference threads: 4 intra-op and 1 inter-op for both implementations. ONNX Runtime used `CPUExecutionProvider` and sequential execution.
- Shared inputs: English, voice `af_heart`, speed 1.0, and the same three single-sentence prompts below.
- Kokoro: `kokoro==0.9.4`, PyTorch `2.6.0+cpu`, model revision `hexgrad/Kokoro-82M@f3ff3571791e39611d31c381e3a41a3af07b4987`.
- ONNX: `kokoro-onnx==0.6.1`, `onnxruntime==1.32.0`, release `model-files-v1.1`, int8 `kokoro-v1.0.int8.onnx`.

Each prompt had a warmup excluded from the results, then five measured warm runs. The ONNX medium group was completed across two processes: four samples followed an in-process warmup in the first process; the fifth used a fresh process with a new in-process warmup. The extra medium sample taken immediately after a process restart, before warming that new process, is excluded. It took 8,687.71 seconds and is not a valid warm sample. A one-thread short warmup was also excluded from the main comparison: it took 65.76 seconds (RTF 16.57), versus 36.81 seconds (RTF 9.28) at four threads.

RTF is measured wall time divided by the audio duration actually produced. TTFA is measured from the start of the synthesis call to the first yielded audio chunk. Every prompt yielded one chunk in both libraries, so TTFA here is the time to synthesize the full sentence; these results do not demonstrate sub-sentence streaming. Audio duration differs slightly between implementations because their synthesis output differs.

## Model and process startup

| Implementation | Python import time | Model/session and voice load |
| --- | ---: | ---: |
| Kokoro / PyTorch CPU | 122.65 s | 17.85 s |
| kokoro-onnx / ONNX Runtime CPU | 4.58 s | 3.93 s |

Import and model initialization are separate from synthesis measurements. The replacement ONNX medium sample used a separate process with 2.32 s import and 7.44 s session/model load; neither duration is included in its RTF or TTFA.

## Five warm runs per prompt

Times are seconds. Each RTF and TTFA list is ordered by run number 1–5. The final column reports the median and min–max range across all five valid warm runs.

| Backend | Prompt | Audio duration | RTF runs 1–5 | RTF median (range) | TTFA runs 1–5 | TTFA median (range) |
| --- | --- | ---: | --- | --- | --- | --- |
| Kokoro / PyTorch | Short, 12 words | 4.650 | 4.085, 3.818, 4.099, 3.367, 3.450 | 3.818 (3.367–4.099) | 18.995, 17.752, 19.062, 15.658, 16.042 | 17.752 (15.658–19.062) |
| Kokoro / PyTorch | Medium, 33 words | 12.625 | 3.810, 3.543, 3.772, 3.608, 3.869 | 3.772 (3.543–3.869) | 48.099, 44.728, 47.617, 45.550, 48.845 | 47.617 (44.728–48.845) |
| Kokoro / PyTorch | Long, 61 words | 22.900 | 3.506, 3.076, 2.877, 2.608, 2.743 | 2.877 (2.608–3.506) | 80.287, 70.445, 65.884, 59.730, 62.806 | 65.884 (59.730–80.287) |
| kokoro-onnx / ORT | Short, 12 words | 3.968 | 8.356, 8.534, 8.019, 8.039, 7.878 | 8.039 (7.878–8.534) | 33.156, 33.862, 31.819, 31.898, 31.261 | 31.898 (31.261–33.862) |
| kokoro-onnx / ORT | Medium, 33 words | 12.011 | 8.188, 10.208, 22.208, 20.834, 9.358 | 10.208 (8.188–22.208) | 98.346, 122.600, 266.729, 250.234, 112.397 | 122.600 (98.346–266.729) |
| kokoro-onnx / ORT | Long, 61 words | 22.080 | 11.697, 13.510, 23.704, 19.517, 16.698 | 16.698 (11.697–23.704) | 258.274, 298.310, 523.392, 430.942, 368.682 | 368.682 (258.274–523.392) |

## Prompts

- Short (12 words): “At sunset, meet me beside the river and plan tomorrow's trip together.”
- Medium (33 words): “Tomorrow morning, our small team will gather in the studio to review the avatar, compare three voices, decide how the opening scene should feel, and record one final playback before sharing the demo.”
- Long (61 words): “During the first quiet hour of Saturday, Maya walked from the station toward the river with a notebook, noticed fresh bread cooling beside an open bakery, watched children carry kites through the market, heard a violinist practicing under an awning, asked a bookseller for directions, found a small cafe, ordered tea, and wrote down why the unfamiliar town already felt welcoming.”

## Recommendation

For CPU development, use the existing PyTorch Kokoro implementation with four intra-op threads and one inter-op thread. It was the faster local option: the medium prompt had median RTF 3.77 and median TTFA 47.62 s, compared with 10.21 and 122.60 s for the five valid ONNX warm runs. Both miss real-time by a wide margin; use local Kokoro for offline voice checks and keep the fake provider for automated/local interactive flows.

For a public demo, use a hosted streaming TTS service instead of CPU synthesis. Deepgram Flux TTS supports streaming WebSocket synthesis and selectable voice IDs; the pricing page lists $0.045 per 1,000 input characters ($45 per 1 million characters). Its “as low as 80 ms” figure is a vendor claim, not a measurement from this app. Example preset IDs are `flux-sienna-en`, `flux-jordan-en`, and `flux-rohan-en`. Aura-2 is a lower-cost hosted option at $0.030 per 1,000 characters ($30 per 1 million); test its streaming latency before using it as a fallback.

No hosted service was called, no account was created, and no paid usage was incurred. The 1.5 s end-of-speech-to-first-audio target remains unverified end to end. This report does not implement Phase 2.

Pricing and capability sources checked 2026-12-17: [Deepgram pricing](https://deepgram.com/pricing), [Deepgram text-to-speech](https://deepgram.com/product/text-to-speech), and [Flux voice catalog and streaming transports](https://developers.deepgram.com/docs/flux-tts/voices).
