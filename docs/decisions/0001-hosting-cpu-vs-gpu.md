# ADR 0001: CPU, scale-to-zero GPU, and hosted speech providers

Date: 2026-12-17
Status: provisional for the Phase 1 gate; Phase 2 remains subject to approval. No provider account was created and no paid resource was purchased.

## Decision

- Develop with fake STT, LLM, and TTS providers by default. Keep local Kokoro optional for offline voice checks; stop optimizing it for CPU. The earlier PyTorch/ONNX comparison was not profiled enough to explain the ONNX slowdown, so its ONNX performance numbers are excluded from this record. The Kokoro rerun was skipped because the existing CPU sweep was not cheap to repeat.
- For the public-demo speech path, use Deepgram Flux STT English plus streaming Flux TTS, subject to a hard $10/day USD aggregate spend cap and the limits below. This is a candidate recommendation, not a provider integration or measured app latency. Aura-2 is the lower-cost hosted TTS fallback if it meets the streaming needs; Nova-3 Monolingual is the lower-cost hosted STT fallback if its turn behavior is sufficient.
- Do not choose GPU hosting for production yet. Keep Modal scale-to-zero with one NVIDIA L4 as a priced self-hosted benchmark option. Measure cold-start and end-to-end latency before deciding whether GPU hosting is worth its active-time cost.

## Current hosted pricing

Prices checked on 2026-12-17 from provider pricing pages. Estimates are usage-only and exclude application hosting, taxes, and any applicable plan conditions.

| Service | Published pay-as-you-go rate | Normalized estimate |
| --- | ---: | ---: |
| Deepgram Flux TTS | $0.045 / 1,000 input characters | $45 / 1M characters |
| Deepgram Aura-2 TTS | $0.030 / 1,000 input characters | $30 / 1M characters |
| Deepgram Flux STT English, streaming | $0.0065 / audio minute | $0.39 / 60-minute hour |
| Deepgram Nova-3 Monolingual STT, streaming | $0.0048 / audio minute | $0.288 / 60-minute hour |

Flux is selected provisionally for TTS because it has a streaming WebSocket API and a current English voice catalog that can support fixed presets. The public demo can present three fixed choices such as `flux-sienna-en`, `flux-jordan-en`, and `flux-rohan-en`. The provider advertises first audio “as low as 80 ms”; this is not measured by this app and is not an end-to-end latency promise. See [Deepgram pricing](https://deepgram.com/pricing), [Flux TTS streaming behavior](https://developers.deepgram.com/docs/twilio-and-deepgram-tts), and the [Flux voice catalog](https://developers.deepgram.com/docs/flux-tts/voices).

The current [Flux TTS WebSocket docs](https://developers.deepgram.com/docs/twilio-and-deepgram-tts) describe a `SpeechStarted` marker, binary audio frames, and a `SpeechMetadata` end-of-turn message; they do not document per-word or per-phoneme output timestamps. The [Aura-2 speak endpoint](https://developers.deepgram.com/reference/text-to-speech/speak-request) documents generated audio as the response, not word or phoneme timing. Do not make lip movement depend on provider timing metadata. A browser spike routed audio alone through HeadAudio into TalkingHead and observed eight blend-shape updates, including `viseme_DD`, `viseme_RR`, and `viseme_CH`; no transcript or word/phoneme timestamps were passed to the lip-sync path. The spike is documented in [third-party licenses](../licenses.md) and its method is in this ADR. This validates a feasible audio-driven path on the tested sample, not production lip-sync quality. HeadAudio warns of less reliable behavior in noisy audio; validate with chosen voices and target browsers before public launch.

## Scale-to-zero GPU option

Modal's current published rates are $0.000206 per L4 GPU-second, $0.0000131 per physical CPU-core-second, and $0.00000222 per GiB-second. For comparison, assume 4 vCPU (2 physical cores), 8 GiB RAM, and one L4:

| Placement | Cost per active hour | 10 active h/month | 100 active h/month | 730 active h/month |
| --- | ---: | ---: | ---: | ---: |
| CPU, 4 vCPU + 8 GiB | $0.158256 | $1.58 | $15.83 | $115.53 |
| CPU + one L4, same CPU and RAM | $0.899856 | $9.00 | $89.99 | $656.89 |

Modal says compute is not billed once all containers have scaled to zero. The calculation excludes model volume storage, network egress, startup time, and external provider charges. A default idle grace period can add billed time before the last container scales to zero. Rates and scale-to-zero behavior are on [Modal pricing](https://modal.com/pricing); the [resource guide](https://modal.com/docs/guide/resources) clarifies that CPU counts are physical cores (two vCPU each). These are published estimates, not an account quote or purchase.

## Placement, model size, and latency comparison

| Placement | Whisper size | Cost | Latency evidence / expectation |
| --- | --- | ---: | --- |
| CPU, local or cloud | tiny: 39M parameters / 75 MB; base: 74M / 145 MB; small: 244M / 484 MB CTranslate2 artifact | $0.158256 / active hour for the assumed Modal 4 vCPU + 8 GiB allocation | On this Core 5 120U, tiny median RTF was 0.115–0.257 across the three synthetic clips. Small median short-clip RTF was 3.386 (16.639 s for a 4.913 s clip); not viable for short interactive turns here. These local results do not predict another CPU host. |
| Scale-to-zero Modal L4 | large-v3-turbo: 809M parameters; OpenAI's reference lists about 6 GB VRAM | $0.899856 / active hour for the assumed 4 vCPU + 8 GiB + L4 allocation; compute stops after scale-to-zero | No GPU was available, so latency is unknown. Keep the under-1.5 s end-of-speech-to-first-audio goal unverified; model loading and scale-from-zero may add startup delay. |
| Hosted Deepgram STT/TTS | Hosted model weights/size are not published in the cited pricing/docs | $0.0065 / STT audio minute plus $0.045 / 1,000 TTS characters for Flux | Deepgram describes Flux STT as having about 260 ms end-of-turn detection and advertises Flux TTS first audio “as low as 80 ms.” These are provider claims for separate stages, not measured application latency. |

Whisper model sizes are from the [OpenAI Whisper repository](https://github.com/openai/whisper); converted CPU artifact sizes and licenses are from the exact [tiny](https://huggingface.co/Systran/faster-whisper-tiny/tree/d90ca5fe260221311c53c58e660288d3deb8d356), [base](https://huggingface.co/Systran/faster-whisper-base/tree/ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66), and [small](https://huggingface.co/Systran/faster-whisper-small/tree/536b0662742c02347bc0e980a01041f333bce120) benchmark artifacts. The approximate Flux STT turn-detection figure is from its [official quickstart](https://developers.deepgram.com/docs/flux/quickstart). Modal and Deepgram prices are linked above. No GPU latency has been inferred from vendor model-size data.

## CPU STT evidence and hosted fallback

The local STT benchmark used faster-whisper 1.2.1, CTranslate2 4.9.3, Python 3.12.11, four CPU threads, and `int8` requested (`int8_float32` reported by CTranslate2). On an Intel Core 5 120U, `small` had short/medium/long median RTFs of 3.386 / 0.809 / 0.496; all five short runs were slower than the 4.913-second input clip. Use hosted streaming STT for the public demo. Tiny and base were faster than real time on this synthetic speech set, but their accuracy is not validated on user microphones. Raw five-run measurements and power/environment notes are in [the STT report](../stt-benchmark.md).

## Public demo limits

Use these initial hard limits for the public demo:

| Limit | Value | User-visible behavior |
| --- | ---: | --- |
| Concurrent sessions | 5 | Reject the next session before paid inference with “Demo is busy. Try again shortly.” |
| Generated text sent to TTS per session | 10,000 characters | Stop further paid speech generation and show “Session speech limit reached. Start a new session.” |
| Aggregate paid inference spend | $10 USD per UTC day across LLM, STT, and TTS | Fail closed before a request that would exceed the cap and show “Today’s demo usage limit has been reached. Please come back tomorrow.” |

Enforce the daily cap with a shared, durable UTC spend counter and fail closed if usage cannot be checked; a per-process counter would reset on restart and is not sufficient. The quota and UI behavior are documented recommendations only and are not implemented in Phase 1.

## Trade-offs and open checks

- Fake providers keep local iteration deterministic and free; they do not validate vendor behavior or end-to-end timing.
- Hosted speech avoids local CPU throughput problems, but adds network latency, per-use cost, and third-party processing of transient audio/text. Review provider privacy/retention terms before any integration.
- Audio-driven lip-sync avoids dependence on TTS word timings, but can be less precise than aligned phoneme data; the spike did not test different voices, accents, noisy input, interruption, or mobile browsers.
- No end-to-end performance was measured. The under-1.5-second target remains open; vendor TTFB claims are not substitutes for a real app measurement.

Pricing sources checked 2026-12-17: [Deepgram pricing](https://deepgram.com/pricing) and [Modal pricing](https://modal.com/pricing). No signup, API call, paid service, or deployment is included in this decision.
