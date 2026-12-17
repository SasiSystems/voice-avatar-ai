# ADR 0001: CPU, GPU, and hosted TTS comparison

Date: 2026-12-17
Status: provisional; revisit after end-to-end benchmarks. No provider account was created and no paid resource was purchased.

## Cost model

Modal provides comparable CPU, memory, and GPU rates on one public pricing page. The amounts below use its listed rates as of 2026-12-17; they are illustrative compute costs, not a quote or purchase.

Assumption: 4 vCPU (2 physical CPU cores) and 8 GiB RAM. The GPU option adds one NVIDIA L4. Costs vary with billed active time; the examples use per-second rates converted to active hours.

| Configuration | Cost per active hour | 10 active h/month | 100 active h/month | 730 active h/month |
| --- | ---: | ---: | ---: | ---: |
| CPU, 4 vCPU + 8 GiB | $0.158256 | $1.58 | $15.83 | $115.53 |
| CPU + one L4, same CPU and RAM | $0.899856 | $9.00 | $89.99 | $656.89 |

The GPU increment is $0.7416 per active hour. Modal states that idle resources are not billed, so a scale-to-zero service costs compute only while active; model storage, egress, LLM usage, and startup delay are excluded. Modal's Starter plan lists $0 monthly plus compute and $30/month in included compute credits; credits are not assumed in the estimates. These rates exclude a full deployment quote and use the published function-compute pricing. Sources: [Modal pricing](https://modal.com/pricing) and [Modal billing](https://modal.com/docs/guide/billing).

### Hosted TTS options

Deepgram bills TTS by input characters, with no minimums; concurrency limits apply by project, plan, and region. The following costs are usage-only and do not include application hosting or other pipeline providers.

| Hosted option | Published rate | Cost per 1 million input characters | Use |
| --- | ---: | ---: | --- |
| Aura-1 | $0.015 / 1,000 characters | $15 | Lowest listed cost; no latency measured here. |
| Aura-2 | $0.030 / 1,000 characters | $30 | Lower-cost fallback candidate. |
| Flux TTS | $0.045 / 1,000 characters | $45 | Recommended public-demo candidate for its streaming WebSocket API and voice selection. Deepgram advertises first audio “as low as 80 ms”; this is a vendor claim, not an app measurement. |

Flux supports voice IDs such as `flux-sienna-en`, `flux-jordan-en`, and `flux-rohan-en` for three selectable presets. The provider has not been called or evaluated in this repository. Sources: [Deepgram pricing](https://deepgram.com/pricing), [Deepgram TTS product](https://deepgram.com/product/text-to-speech), and [Flux voice catalog](https://developers.deepgram.com/docs/flux-tts/voices).

## Whisper sizing

| Placement | Initial model | Published size | Trade-off |
| --- | --- | --- | --- |
| CPU | <code>small</code>, faster-whisper int8 | 244M parameters; OpenAI lists about 2 GB VRAM for the original model. faster-whisper's CPU example reports about 1.5 GB RAM for small int8. | Lower cost and memory, with an accuracy trade-off against larger models. |
| GPU | <code>large-v3-turbo</code>, faster-whisper fp16 or int8_float16 | 809M parameters; OpenAI lists about 6 GB VRAM. L4 has 24 GB GPU memory. | More recognition headroom; the model fits with room for other GPU stages. |

OpenAI's speed figures are relative to large and measured on an A100, not an L4 latency promise. faster-whisper reports small int8 on an Intel i7-12700K, 8 threads, at 1m42s for 13 minutes of audio and roughly 1.5 GB RAM. Treat those as published references, not a benchmark for this service.

Sources: [Whisper model sizes](https://github.com/openai/whisper), [faster-whisper benchmarks](https://github.com/SYSTRAN/faster-whisper), [NVIDIA L4 specifications](https://www.nvidia.com/en-us/data-center/l4/).

## Latency evidence

| Placement | Measured evidence | Interpretation |
| --- | --- | --- |
| CPU, Kokoro / PyTorch | On Intel Core 5 120U, four intra-op and one inter-op thread: 33-word sentence median RTF 3.77 and TTFA 47.62 s; 61-word sentence median RTF 2.88 and TTFA 65.88 s. | Best local CPU option in the comparison, but still slower than real time. Suitable for offline development and voice checks, not live public turns. |
| CPU, kokoro-onnx int8 | Same CPU and thread settings: valid warm median RTF 10.21 / TTFA 122.60 s for the 33-word sentence; long sentence median RTF 16.70 / TTFA 368.68 s. | Slower and more variable than PyTorch Kokoro on this host. A restart sample without a warmup was excluded from the warm set. |
| Hosted TTS | Flux provider advertises “as low as 80 ms”; no request or end-to-end measurement was made. | Candidate only. Provider latency, network, LLM, and client playback need measurement before public release. |
| GPU | The V1 goal remains under 1.5 s from end of speech to first audio; no GPU was available. | No GPU result or full-pipeline result is claimed. |

The local benchmark measures TTS call-to-first-yield only. Each input was a single sentence and each library yielded one complete sentence chunk, so it does not represent the full end-of-speech-to-first-playable-audio path. See [the full benchmark report](../tts-benchmark.md).

## Decision

For CPU development, use Kokoro 0.9.4 with PyTorch CPU, `af_heart`, four intra-op and one inter-op thread. It was materially faster than `kokoro-onnx` on this machine and keeps local voice checks offline; the trade-off is 2.88–3.82 median RTF, which misses real time. Keep fake TTS for automated/local interactive flows.

For the public-demo recommendation, use Deepgram Flux TTS over its streaming WebSocket API with three fixed voice IDs, subject to a later latency and privacy review. Aura-2 at $30 per million input characters is the lower-cost fallback option if it meets the latency target. Keep a scale-to-zero Modal L4 deployment as the self-hosted GPU option to benchmark against the hosted service; at 100 active hours it is about $89.99 for the stated CPU, memory, and GPU allocation. No account, service integration, paid usage, or deployment is included in this decision.

Do not choose between GPU hosting and hosted TTS for production until the end-to-end streamed pipeline is measured. No paid provider action is authorized by this record.
