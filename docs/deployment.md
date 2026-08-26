# Deployment

## GitHub

Upload the repository root; the root must contain README.md, zturn/, web/, tests/, and .github/.

## FastAPI

`python -m zturn`

## Docker

`docker compose up --build`

## Cloudflare Tunnel

Create a remotely managed tunnel in the Cloudflare dashboard, add a public
hostname, and set its service URL to `http://zturn:8000`.

Run the application with the tunnel token:

```bash
export CLOUDFLARE_TUNNEL_TOKEN='your-tunnel-token'
docker compose --profile cloudflare up --build
```

The `cloudflared` container is enabled only with the `cloudflare` profile, so
the regular Docker command remains local-only. The token is passed through the
environment and is not stored in this repository.

Do not commit `zturn.db`.
