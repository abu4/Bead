# Zturn Ternary Lab v0.1.5-beta

A bilingual educational platform for ternary computing, circuit experimentation, and Tri-Scratch programming.

## What is real in this release

- FastAPI application with registration/login demo authentication.
- Research workflow scaffold with per-user persistence in SQLite.
- Ternary Circuit Lab with component placement, wires, digital-state simulation, challenges, and soldering state.
- Binary reference board vs. ternary reconstruction game flow.
- Tri-Scratch block editor, compiler, Trit VM, and Circuit → Scratch bridge.
- Ternary history timeline in Chinese and English.
- Docker and GitHub Actions.

## Important scope

This is an educational digital/ternary simulator, not SPICE and not a physical-circuit solver. The BitNet feature is a small educational ternary dot-product/VM demonstration and is not Microsoft's BitNet/bitnet.cpp.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m zturn
```

Open http://127.0.0.1:8000

## Tests

```bash
python -m pytest -q
```

## Docker

```bash
docker compose up --build
```

To publish the container through Cloudflare Tunnel, set a remotely managed
tunnel token and enable the Cloudflare profile:

```bash
export CLOUDFLARE_TUNNEL_TOKEN='your-tunnel-token'
docker compose --profile cloudflare up --build
```

## Main pages

- `/` Home
- `/register` Register
- `/login` Login
- `/research` Research API (authenticated)
- `/game` Binary-vs-ternary challenge mode
- `/circuit` Ternary Circuit Lab
- `/scratch` Tri-Scratch
- `/history` Ternary history
