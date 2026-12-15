# Third-party licenses

License review date: 2026-12-15. Verify the exact package, model revision, and redistributed asset before publishing a demo. This list covers selected project dependencies and the artifacts exercised by the spike.

| Component | Version or artifact | Code / asset license | Notes |
| --- | --- | --- | --- |
| Kokoro Python | 0.9.4 | Apache-2.0 | Package source: [hexgrad/kokoro](https://github.com/hexgrad/kokoro). |
| Kokoro model and voice assets | <code>hexgrad/Kokoro-82M</code> | Apache-2.0 | The model card declares Apache-2.0 for the repository and weights: [Hugging Face model card](https://huggingface.co/hexgrad/Kokoro-82M). |
| Silero VAD | 6.2.3, <code>silero_vad.onnx</code> at commit <code>5cd7945676eb32225748052e2e6a0580e4686a08</code> | MIT per maintainer | Weight SHA-256: <code>1a153a22f4509e292a94e67d6f9b85e8deb25b4988682b7e174c65279d8788e3</code>. The upstream maintainer confirmed MIT applies to this exact model revision and SHA-256. The README badge alt text says CC BY-NC 4.0, but the badge links to the repository MIT license; the maintainer clarification resolves this artifact. [Maintainer clarification](https://github.com/snakers4/silero-vad/discussions/817). |
| faster-whisper | Selected for later STT implementation; version pinned when added | MIT | Project code: [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper). |
| Whisper <code>small</code> / <code>large-v3-turbo</code> weights | OpenAI model files | MIT | OpenAI states model code and weights are MIT: [Whisper repository](https://github.com/openai/whisper) and [model card](https://github.com/openai/whisper/blob/main/model-card.md). |
| TalkingHead | 1.8.2 | MIT | Browser avatar renderer: [TalkingHead repository](https://github.com/met4citizen/TalkingHead). |
| Three.js | 0.186.0 | MIT | Renderer dependency used by TalkingHead: [Three.js repository](https://github.com/mrdoob/three.js). |
| Spike avatar <code>mpfb.glb</code> | TalkingHead sample asset | CC0 | Included only on the separate spike branch. Upstream lists the asset under CC0: [sample avatar license note](https://github.com/met4citizen/TalkingHead#avatars). It is not included on the foundation branch. |

## Distribution notes

- Do not substitute a model or voice pack without checking its exact weight and voice-asset terms.
- The spike used Kokoro voice IDs <code>af_heart</code>, <code>af_bella</code>, and <code>am_michael</code>; their assets are in the Kokoro model repository listed above.
- No model weights are downloaded or loaded by the Phase 1 API.
- Recheck licenses for each font, sound, avatar, and model artifact added to the app.