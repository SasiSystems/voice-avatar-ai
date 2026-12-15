# Voice Avatar AI

A browser based voice conversation with a client rendered 3D avatar is the project goal. The repository is in active development; the Phase 0 audit found only a README, so no production readiness or shipped product is claimed.

## Phase 1 status

The Phase 1 foundation adds a minimal Next.js app, a typed FastAPI health service, versioned protocol and architecture documents, license notes, and CI. The Kokoro plus TalkingHead timing spike is maintained on its own branch, <code>codex/kokoro-talkinghead-spike</code>; it is not part of this foundation branch.

The app does not yet provide conversation controls. Those are scheduled for the later roadmap phases.

## Requirements

- Python 3.12.11, managed by uv 0.8.5
- Node.js 24.16.0 and pnpm 12.26.0
- Docker Compose v2 for container runs

## Local development

Copy <code>.env.example</code> to <code>.env</code>, then set an OpenAI-compatible base URL, model name, and API key before adding a real provider.

~~~powershell
uv sync --locked --all-groups
uv run uvicorn api.main:app --app-dir apps/api/src --env-file .env --reload
~~~

In another terminal:

~~~powershell
corepack enable
pnpm install --frozen-lockfile
pnpm --dir apps/web dev
~~~

The API health endpoint is <code>http://localhost:8000/health</code>; the web app is at <code>http://localhost:3000</code>.

## Containers

After copying and filling <code>.env</code>, run <code>docker compose up --build</code>. The API and web containers expose ports 8000 and 3000.

## Checks

~~~powershell
uv run ruff check .
uv run mypy apps/api/src
uv run pytest apps/api/tests
pnpm --dir apps/web lint
pnpm --dir apps/web typecheck
pnpm --dir apps/web test
pnpm --dir apps/web e2e
~~~

## Product scope

The initial release targets push-to-talk and hands-free voice, live transcript, streamed replies, interruption, a client side 3D avatar with lip sync, three preset voices, three personas, text input, latency metrics, and a public demo. See <code>docs/roadmap.md</code> for phase gates and excluded work.

## License

This repository is licensed under the MIT License; see <code>LICENSE</code>. Third party assets and model weights have separate terms documented in <code>docs/licenses.md</code>.