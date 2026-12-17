# faster-whisper warm CPU STT benchmark

Measured: 2026-12-17 on the local Windows host. These are STT-stage measurements only; they do not include VAD, WebSocket transport, an LLM, TTS, or end-to-end turn latency.

## Machine and environment

- CPU: Intel Core 5 120U, 12 logical processors; no GPU.
- Runtime: Python 3.12.11, `faster-whisper==1.2.1`, `ctranslate2==4.9.3`, and `av==18.1.1`. System Python was not changed.
- Device: CPU. Requested `compute_type=int8`; CTranslate2 reported `int8_float32` on this CPU.
- Threads: `cpu_threads=4`, `num_workers=1`; `beam_size=5`, temperature 0, English, no VAD filter, no word timestamps.
- Power: Samsung Mode; plugged into AC with 17% battery reported by the post-run Windows battery snapshot.
- Thermal state: no readable thermal sensor was available, so temperature/throttling could not be confirmed.
- Other activity: a coarse pre-run process snapshot showed PowerShell, Console Host, and Idle; the Python benchmark was the active inference workload. Other interactive applications were not closed or measured, so this was not an isolated machine benchmark.

## Inputs and method

The same three English clips were used for every model. They were generated locally with Windows System.Speech (Zira), mono at 22.05 kHz; they are clean synthetic speech, not microphone recordings. Each model/clip pair received one warm-up followed by five timed warm runs. RTF is inference wall time divided by source audio duration; below 1.0 means faster than real time. Median and min–max are computed from the five timed runs. Transcription accuracy on this small synthetic set is not a measure of real-world accuracy.

| Clip | Words | Audio duration |
| --- | ---: | ---: |
| Short | 12 | 4.913 s |
| Medium | 33 | 12.677 s |
| Long | 61 | 22.735 s |

The model initialization column is the time to construct/load the model in that run. The base and small figures include downloading their model artifacts; they are cold-start observations, not comparable warm-load timings. Timed inference runs start after loading and per-clip warm-up.

## Results

Each run list contains the five warm RTFs in run order. All values are rounded to three decimals for readability.

| Model | Model init | Clip | Median RTF (min–max) | Five warm RTFs |
| --- | ---: | --- | ---: | --- |
| tiny | 3.964 s | Short | 0.257 (0.249–0.478) | 0.478, 0.251, 0.249, 0.257, 0.343 |
| tiny |  | Medium | 0.149 (0.121–0.186) | 0.149, 0.139, 0.121, 0.186, 0.153 |
| tiny |  | Long | 0.115 (0.110–0.148) | 0.115, 0.126, 0.112, 0.110, 0.148 |
| base | 82.557 s* | Short | 0.620 (0.516–0.937) | 0.516, 0.566, 0.937, 0.926, 0.620 |
| base |  | Medium | 0.255 (0.218–0.483) | 0.241, 0.255, 0.426, 0.483, 0.218 |
| base |  | Long | 0.607 (0.475–0.644) | 0.475, 0.603, 0.607, 0.644, 0.620 |
| small | 43.917 s* | Short | 3.386 (1.257–3.587) | 3.386, 3.587, 3.398, 2.126, 1.257 |
| small |  | Medium | 0.809 (0.685–1.810) | 0.685, 0.863, 0.782, 0.809, 1.810 |
| small |  | Long | 0.496 (0.472–0.600) | 0.479, 0.506, 0.496, 0.600, 0.472 |

`*` Model download time is included. The tiny artifact was already cached when that model was initialized.

The model artifacts used were `Systran/faster-whisper-tiny` at `d90ca5fe260221311c53c58e660288d3deb8d356` (SHA-256 `dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1`), `Systran/faster-whisper-base` at `ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66` (SHA-256 `d01c3014881c9c6f3133c182f3d2887eb6ca1c789a7538c5c007196857a0a6a9`), and `Systran/faster-whisper-small` at `536b0662742c02347bc0e980a01041f333bce120` (SHA-256 `3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671`).

## Decision

`small` is not viable for short interactive CPU turns on this machine: its five short-clip runs all exceeded real time, with a median of 16.639 seconds to transcribe a 4.913-second clip (RTF 3.386). Its medium and long medians were below real time, but one medium run also exceeded real time. Use a hosted streaming STT provider for the public demo; Deepgram Flux STT English is the recommended candidate at the currently listed $0.0065 per audio minute. Deepgram lists Nova-3 Monolingual streaming at $0.0048/min as a lower-cost option if its feature behavior is sufficient. No provider request, account, or purchase was made. Pricing source: [Deepgram pricing](https://deepgram.com/pricing); current Flux streaming behavior and word-level transcript timing are described in the [Flux STT quickstart](https://developers.deepgram.com/docs/flux/quickstart).

For local development, `tiny` was faster than real time on this synthetic set; keep it optional and behind the STT interface. Do not infer production transcription quality from these Zira clips. This report does not implement Phase 2.
