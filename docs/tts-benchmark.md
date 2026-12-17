# Kokoro CPU benchmark and TTS decision

The Kokoro CPU run below was measured on 2026-12-17 during the earlier spike. It was not repeated: the prior sweep was too slow to justify another run after the decision to stop local CPU optimization. The earlier run did not capture power mode, battery/AC state, thermal state, or background process load, so treat these numbers as indicative local observations rather than a controlled comparison.

## Machine and configuration

- CPU: Intel Core 5 120U, 12 logical processors; no GPU.
- Runtime: Python 3.12.11, `kokoro==0.9.4`, `torch==2.6.0+cpu`.
- Model: `hexgrad/Kokoro-82M` at revision `f3ff3571791e39611d31c381e3a41a3af07b4987`.
- Voice: `af_heart`; English; speed 1.0; four intra-op and one inter-op thread.
- Each of the three prompts had a warmup excluded from the results, then five measured warm runs.
- RTF is synthesis wall time divided by produced audio duration. TTFA is measured from synthesis call start to the first yielded chunk. Each sentence yielded one complete-sentence chunk, so TTFA is not sub-sentence streaming latency.

## Model and process startup

| Startup stage | Time |
| --- | ---: |
| Python/package import | 122.65 s |
| Model and voice load | 17.85 s |

Startup is separate from the warm synthesis figures below. These durations are from the earlier run and do not include an audio end-to-end turn.

## Five warm runs per prompt

| Prompt | Words | Audio duration | Median RTF (min–max) | Median TTFA (min–max) |
| --- | ---: | ---: | ---: | ---: |
| Short | 12 | 4.650 s | 3.818 (3.367–4.099) | 17.752 s (15.658–19.062) |
| Medium | 33 | 12.625 s | 3.772 (3.543–3.869) | 47.617 s (44.728–48.845) |
| Long | 61 | 22.900 s | 2.877 (2.608–3.506) | 65.884 s (59.730–80.287) |

Prompts:

- Short (12 words): “At sunset, meet me beside the river and plan tomorrow's trip together.”
- Medium (33 words): “Tomorrow morning, our small team will gather in the studio to review the avatar, compare three voices, decide how the opening scene should feel, and record one final playback before sharing the demo.”
- Long (61 words): “During the first quiet hour of Saturday, Maya walked from the station toward the river with a notebook, noticed fresh bread cooling beside an open bakery, watched children carry kites through the market, heard a violinist practicing under an awning, asked a bookseller for directions, found a small cafe, ordered tea, and wrote down why the unfamiliar town already felt welcoming.”

No ONNX benchmark numbers are retained here because that comparison did not capture enough evidence to explain the observed slowdown.

## Recommendation

- **CPU development:** use fake TTS by default. Kokoro/PyTorch may remain optional for offline voice checks; the 33-word prompt measured RTF 3.772 and TTFA 47.617 s, so it is unsuitable for live CPU replies. Do not spend more time optimizing it on this CPU.
- **Public demo:** use hosted streaming Deepgram Flux TTS behind the $10/day aggregate cap and per-session character limit in the [hosting ADR](decisions/0001-hosting-cpu-vs-gpu.md). Deepgram lists $0.045 per 1,000 input characters ($45 per million); Aura-2 is a lower-cost fallback at $0.030 per 1,000 ($30 per million). Deepgram advertises Flux TTS first audio “as low as 80 ms”; this provider claim has not been measured in the app.

Flux voice presets such as `flux-sienna-en`, `flux-jordan-en`, and `flux-rohan-en` can provide three fixed choices. No hosted API request, account signup, paid usage, or deployment was made. The under-1.5-second end-of-speech-to-first-audio goal remains unverified end to end. Pricing and capability sources checked 2026-12-17: [Deepgram pricing](https://deepgram.com/pricing), [Flux TTS streaming behavior](https://developers.deepgram.com/docs/twilio-and-deepgram-tts), and the [Flux voice catalog](https://developers.deepgram.com/docs/flux-tts/voices).
