# ADR 0001: CPU and GPU hosting comparison

Date: 2026-12-15
Status: provisional; revisit after end-to-end benchmarks. No provider account was created and no paid resource was purchased.

## Cost model

Modal is used as a rate comparison because its public page lists CPU, memory, and L4 rates together. These are published Modal Function compute rates, not a quote or purchase.

Assumption for both configurations: 4 vCPU (2 physical CPU cores) and 8 GiB RAM, billed for 730 active hours in a month. The GPU case adds one NVIDIA L4. Modal lists CPU at $0.0000131 per physical core-second, memory at $0.00000222 per GiB-second, and L4 at $0.000206 per GPU-second.

| Configuration | Compute per active hour | 730 active hours |
| --- | ---: | ---: |
| CPU, 4 vCPU + 8 GiB | $0.158256 | $115.53 |
| CPU plus 1 L4, same CPU and RAM | $0.899856 | $656.89 |

The GPU increment is about $0.7416 per active hour, or $541.37 per 730-hour month. This excludes storage, egress, LLM API usage, and observability. Modal's Starter plan lists $0 monthly plus compute and $30 of included compute credits; credits are not assumed. Modal says scaled-to-zero containers incur no idle compute charge. The table is a full-active-month scenario, not a low-utilization demo forecast. These Function rates use preemptible compute.

Sources: [Modal pricing](https://modal.com/pricing), [Modal billing](https://modal.com/docs/guide/billing).

## Whisper sizing

| Placement | Initial model | Published size | Trade-off |
| --- | --- | --- | --- |
| CPU | <code>small</code>, faster-whisper int8 | 244M parameters; OpenAI lists about 2 GB VRAM for the original model. faster-whisper's CPU example reports about 1.5 GB RAM for small int8. | Lower cost and memory, with an accuracy trade-off against larger models. |
| GPU | <code>large-v3-turbo</code>, faster-whisper fp16 or int8_float16 | 809M parameters; OpenAI lists about 6 GB VRAM. L4 has 24 GB GPU memory. | More recognition headroom; the model fits with room for other GPU stages. |

OpenAI's speed figures are relative to large and measured on an A100, not an L4 latency promise. faster-whisper reports small int8 on an Intel i7-12700K, 8 threads, at 1m42s for 13 minutes of audio and roughly 1.5 GB RAM. Treat those as published references, not a benchmark for this service.

Sources: [Whisper model sizes](https://github.com/openai/whisper), [faster-whisper benchmarks](https://github.com/SYSTRAN/faster-whisper), [NVIDIA L4 specifications](https://www.nvidia.com/en-us/data-center/l4/).

## Latency evidence

| Placement | Expected end-of-speech to first audio | Evidence |
| --- | --- | --- |
| CPU | End-to-end value not measured; likely to miss the 1.5 s target until streaming is benchmarked. | Kokoro CPU spike generated a full 3.575-second utterance in 8.819 seconds after startup (2.47 real-time factor). It did not measure first audio, VAD, STT, or LLM time. |
| GPU | Under 1.5 s is the V1 target, not a measurement or promise. | No GPU was available. Benchmark the full streamed pipeline before selecting hardware. |

The CPU spike generated the full utterance and so is a throughput reference, not a time-to-first-audio benchmark. Record both configurations from end of speech to first playable audio after the streamed pipeline exists.

## Decision

Use CPU for local development and CI. Keep deployment hardware undecided until the complete streaming path is benchmarked. For a GPU experiment, compare one L4 with faster-whisper large-v3-turbo; choose GPU hosting only if measured first-audio latency materially improves enough to justify the compute increment. Do not deploy or buy capacity without a separate cost review.