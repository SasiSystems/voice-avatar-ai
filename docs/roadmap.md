# Roadmap

## V1 scope

- Push-to-talk and hands-free conversation modes
- Live transcript and streamed assistant replies
- Mid-turn interruption with cancellation and client audio flush
- Client-side TalkingHead 3D avatar with lip sync
- Three preset voices and three personas
- Text input fallback
- Latency metrics
- Public demo

## Explicitly out of scope

- Voice cloning
- Photorealistic video avatars
- Accounts
- Billing
- Database
- Mobile apps

## Phases

1. **Foundation** — repository structure, pinned tooling, environment configuration, CI, health endpoint, decisions, and protocol specification. Current phase.
2. **Text to avatar** — streamed text response, sentence synthesis, browser audio, and TalkingHead timing.
3. **Voice in** — microphone capture, push-to-talk, hands-free mode, VAD, STT, and live transcript.
4. **Interruption and latency** — cancellation, stale turn rejection, audio queue flush, and measurement against the first-audio target.
5. **Polish and hardening** — accessibility, responsive states, limits, origin checks, load behavior, and full conversation browser coverage.
6. **Deploy** — compare hosting options and costs; ask before any paid deployment or purchase.
7. **Showcase** — README, live link, architecture diagram, and measured CPU/GPU benchmarks.