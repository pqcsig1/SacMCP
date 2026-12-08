# Deploying the SAC Agent on Flux

The SAC Agent ships as a Docker image, so it deploys on Flux through the
documented "deploy with docker" flow:
<https://docs.runonflux.com/fluxcloud/register-new-app/deploy-with-docker/>

## Prerequisites

- A published image on a public registry, for example
  `ghcr.io/pqcsig1/sacmcp:latest`. Build and push it with:

  ```bash
  docker build -t ghcr.io/pqcsig1/sacmcp:latest .
  docker push ghcr.io/pqcsig1/sacmcp:latest
  ```

- A durable database. Container storage on Flux is ephemeral, so run Postgres
  externally (or accept losing the audit log on redeploy) and set `DATABASE_URL`
  to a `postgresql+asyncpg://...` connection string.
- For x402 monetization: a receiving wallet (`X402_PAY_TO`), a facilitator
  (`X402_FACILITATOR_URL`), and `X402_ENABLED=true`. USDC settles on the chain
  configured by `X402_NETWORK` (default `base`).

## Deployment steps

1. Register a new application in FluxCloud and paste the contents of
   `deploy/flux/docker-compose.flux.yml` as the app definition.
2. Set the environment variables in the app configuration: `DATABASE_URL`
   (required), `TAVILY_API_KEY` and `GOOGLE_API_KEY` (optional, enable web
   discovery and transcription), and the `X402_*` values when monetizing.
3. Expose container port `8000` and attach a domain. The MCP endpoint is served
   at `/mcp` over streamable HTTP.
4. Start the app and check the logs: the entrypoint runs migrations and then
   starts the server. A migration failure aborts the start instead of running
   against a mismatched schema.
5. Verify with an MCP client pointing at `https://<your-domain>/mcp`.

## Operational notes

- Per-agent rate limiting is enforced in-process and fails closed. It is scoped
  to a single instance; front multiple replicas with a gateway that shares
  limits if you scale out.
- The server runs as a non-root user with a read-only filesystem; only the
  database holds state.
- Rotate API keys by updating the app environment and redeploying; nothing is
  baked into the image.
