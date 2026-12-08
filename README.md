# SAC Agent (SacMCP)

[![CI](https://github.com/pqcsig1/SacMCP/actions/workflows/ci.yml/badge.svg)](https://github.com/pqcsig1/SacMCP/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.14.0-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![FastMCP](https://img.shields.io/badge/FastMCP-4.x-8A2BE2.svg)
![Code style](https://img.shields.io/badge/code%20style-ruff-000000.svg)

<picture>
  <source media="(max-width: 480px)" srcset="assets/hero-mobile.svg">
  <img src="assets/hero.svg" alt="SAC Agent: research, decide, harden, monetize">
</picture>

**Agentic commerce infrastructure, secure by design.** SAC Agent is an MCP
service that gives agents just-in-time protocol intelligence: which agentic
commerce protocol fits the job, how to integrate it without handing an
autonomous agent the keys, and how to charge for the call. It is
infrastructure, not an assistant: built to run continuously, be called by
machines, and settle payments without a human in the loop. Run it as a
container on any cloud, Flux included, and flip on x402 to settle every paid
call in USDC. For operators that makes it a revenue rail; for agents, a
dependable utility.

## Why operators run SAC Agent

| Benefit | What you get |
| --- | --- |
| **Protocol intelligence on demand** | Agents research, select, and fetch hardening guidance at runtime, instead of a human reading spec repos for a week. |
| **Hardened integrations by default** | Eight baseline secure-by-design controls plus per-protocol priority guidance: scoped delegation tokens, signature verification, amount caps, confirmation gates. |
| **A payment rail for your endpoints** | x402 gating per tool call: unpaid calls get machine-readable payment requirements, and settlements land in your audit log and your wallet. |
| **Runs where your agents run** | One Docker image for any cloud, decentralized Flux included. On-chain settlement doubles as a reconciliation trail. |
| **Zero-key quickstart** | Runs offline with no credentials; each key unlocks one capability (Tavily web discovery, Gemini transcription, Opik tracing). |
| **Open, auditable foundation** | The catalog is plain JSON, every security control is readable code, and there is no hidden logic between your agent and its payments. |

### Open source is the point

SAC Agent is built to be read. The protocol catalog and security guidance are
versioned JSON you can review in minutes, the scoring behind the five-second
decision aid is deterministic and explainable, and the payment path is short
enough to audit end to end. New protocols and hardening notes land as pull
requests against `data/`, so the catalog improves in public.

### The tools

| Tool | What it does |
| --- | --- |
| `research_protocols` | Searches the curated catalog (MCP, ACP, UCP, AP2, TACP, x402, MPP, A2A) and optionally the live web via Tavily, flagging results that mention no known protocol as discovery candidates. |
| `select_protocol` | The five-second decision aid: ranks protocols for a use case and explains every score. |
| `get_security_recommendations` | Priority controls, baseline controls, and protocol-specific hardening notes for the chosen protocol. |
| `transcribe_youtube` | Timestamped transcripts of protocol talks and explainer videos, powered by Gemini's native video understanding. |

## Demo

The workflow below animates on GitHub: research, the five-second decision aid,
the human confirmation, then the hardening guidance.

<picture>
  <source media="(max-width: 480px)" srcset="assets/demo-mobile.svg">
  <img src="assets/demo.svg" alt="Animated demo: research, decision aid, confirmation, security guidance">
</picture>

Run it yourself against a live server:

```bash
uv run python -m client.demo
# or non-interactively:
uv run python -m client.demo --use-case "monetize an MCP endpoint with USDC" --auto
```

For machine-to-machine flows, the same workflow runs without human stops:
`protocol_selection_workflow(mode="autonomous")` adopts the top pick, pays via
x402, and stays inside the operator's pre-approved budget.

## Architecture & System Design

<picture>
  <source media="(max-width: 480px)" srcset="assets/architecture-mobile.svg">
  <img src="assets/architecture.svg" alt="Architecture: one request path through governance and payment middleware into tools, with three data planes">
</picture>

The server is a FastMCP application with a small, explicit layering.

**Presentation and registration.** `src/server.py` builds the FastMCP app and
registers tools, resources, and prompts through thin router modules. Tool
functions live in `src/tools/`, each documented for the calling agent, and the
business logic sits in `src/app/` so it runs without MCP in tests and the
evaluation harness.

**Governance middleware.** Every tool call passes through
`ToolCallGovernanceMiddleware`, which writes an audit row per call (agent
identity, tool, outcome, duration, and a SHA-256 digest of the arguments rather
than the raw values) and enforces a sliding-window rate limit per agent that
fails closed. When monetization is enabled, a second middleware gates paid
tools: unpaid calls receive machine-readable x402 payment requirements, and
paid calls carry a signed `X-PAYMENT` header that a facilitator verifies before
the tool runs. Settlement is audited the moment verification succeeds, so a
captured payment is on record even if the call fails.

**Data layer.** Protocol knowledge is plain JSON under `data/`: a catalog of
eight protocols and a security guidance document with eight baseline controls
plus per-protocol notes. The audit log is a database table managed by Alembic:
SQLite by default for a zero-config local run, Postgres in the compose stack,
one migration chain for both.

**Integrations.** Everything that needs a key is optional and lazy: Tavily for
web discovery, Gemini for video transcription and the evaluation judge, Opik
for tracing. With no keys set, the server still runs: catalog search,
selection, guidance, and the audit log all work offline.

**Design decisions.** No agent framework is used anywhere; the workflow is
orchestrated by the MCP prompt and the client, which keeps behavior
inspectable and the dependency tree small. The selection scorer is
deterministic keyword scoring rather than an LLM call, so it is fast,
explainable, and testable; a 25-sample evaluation harness with an optional LLM
judge verifies it. Untrusted web content is normalized, capped, and flagged
before it reaches the agent.

**Performance and scale.** The server is stateless apart from the audit
database, so horizontal scaling means more replicas behind a gateway. Tool
calls are in-process function invocations over async I/O; the deterministic
scorer answers in microseconds and the only slow paths (web search, video
transcription) are opt-in and bounded by timeouts and truncation caps. The
in-process rate limiter is scoped to one instance by design; front multiple
replicas with a gateway that shares limits.

## Project Structure

```text
SacMCP/
├── src/
│   ├── server.py                  # FastMCP app, middleware wiring, CLI
│   ├── routers/                   # tools, resources, prompts registration
│   ├── tools/                     # research, select, guidance, transcribe
│   ├── prompts/                   # protocol_selection_workflow (interactive + autonomous)
│   ├── resources/                 # protocol://catalog, guide://mcp-hardening
│   ├── app/                       # catalog scoring, audit, governance, payments,
│   │                              # web discovery, YouTube transcription
│   ├── db/                        # models + async sessions (SQLite/Postgres)
│   ├── config/settings.py         # pydantic-settings configuration
│   └── utils/opik_utils.py        # key-gated Opik tracing
├── alembic/                       # audit log migrations
├── evals/                         # 25-sample dataset + evaluation harness
├── client/demo.py                 # plain-Python interactive MCP client
├── data/                          # protocol catalog, security guidance, raw corpus
├── assets/                        # hero, demo, architecture diagrams (desktop + mobile)
├── deploy/flux/                   # Flux deployment compose + guide
├── .github/                       # CI workflow, Dependabot, CODEOWNERS
├── Dockerfile / docker-compose.yml
├── Makefile
└── .env.sample
```

### Dataset Sources

- `data/protocols.json` — the curated protocol catalog: eight protocols with
  capability coverage, discovery, payment authorization, signing, encryption,
  best-fit notes, and spec repository links.
- `data/security_guidance.json` — eight baseline secure-by-design controls plus
  per-protocol focus areas and hardening notes.
- `data/raw/` — the source corpus the catalog was built from: MCP hardening
  research, agentic commerce market analysis (x402 rails and volume), and
  enterprise mitigation strategies. Research notes compiled for this project.

## Features

### Mandatory Features

**1. MCP server built in Python using FastMCP**
`src/server.py` builds a FastMCP application on Python 3.14 with uv-managed
dependencies. Tools, resources, and prompts register through routers so each
capability stays in its own module.

**2. Four MCP tools**
Four, implemented in `src/tools/`: `research_protocols.py`,
`select_protocol.py`, `get_security_recommendations.py`, and
`transcribe_youtube.py`.

**3. MCP prompts with a user feedback workflow**
`protocol_selection_workflow` in `src/prompts/protocol_selection_workflow.py`
chains research, shortlisting, the decision aid, and guidance into one agentic
workflow. Its default interactive mode stops twice for explicit user input:
protocol selection from a shortlist, and final confirmation before guidance is
fetched. An `autonomous` mode runs the same pipeline without human stops for
pre-authorized machine payments.

### Custom Features

**1. Third-party API integration (web search)**
- **Description:** Third-party APIs to extend the server's
  functionality.
- **Implementation:** `src/app/web_discovery.py` adds live Tavily results to
  `research_protocols(include_web=True)`. Results are normalized, stripped of
  hidden characters, length-capped, and flagged with the known protocols they
  mention so unflagged results surface as candidates for the catalog.

**2. Multimodal LLM calls (video)**
- **Description:** Multimodal LLM calls such as transcribing audio or processing video.
- **Implementation:** `src/app/youtube.py` hands the public video URL straight
  to Gemini, which reads the video natively (no download step). The
  `transcribe_youtube` tool returns a timestamped, length-capped transcript.

**3. Workflow and agentic patterns**
- **Description:** Distinct workflow patterns (sequential,
  conditional branching) and agentic orchestration.
- **Implementation:** The workflow prompt runs a sequential pipeline with hard
  confirmation gates, and branches on user input at two points. The client
  demo implements the same flow programmatically; the `mode` parameter switches
  between interactive and autonomous orchestration.

**4. Human-in-the-loop validation**
- **Description:** An AI Generation → Validation pattern where the
  system waits for explicit human review and approval before proceeding.
- **Implementation:** Two mandatory confirmation stops (shortlist selection,
  final confirmation) in the interactive workflow, mirrored by real terminal
  prompts in `client/demo.py`. The guidance tool is only called after
  confirmation.

**5. Structured outputs with Pydantic**
- **Description:** Structured outputs in LLM calls with Pydantic models to
  ensure consistent, validated responses.
- **Implementation:** Configuration is a pydantic-settings model
  (`src/config/settings.py`), and the evaluation judge returns a validated
  Pydantic verdict with a self-fixing retry when the model replies malformed
  (`evals/run_evals.py`).

**6. Observability with Opik**
- **Description:** Agent observability to track LLM calls, monitor token
  usage, and log traces.
- **Implementation:** `src/utils/opik_utils.py` applies tracing decorators only
  when `OPIK_API_KEY` is set; tools and the judge are traced when enabled, with
  no local side effects otherwise.

**7. Evaluation layer with an LLM judge**
- **Description:** Dataset collection of 20-30 samples with a custom-built evaluator to measure performance.
- **Implementation:** `evals/dataset.json` holds 28 use cases with expected
  winners; `evals/run_evals.py` scores top-1 accuracy (currently 100%) and
  optionally asks a Gemini judge to rate recommendation quality on a 1-5 scale.

**8. Database backend**
- **Description:** Database to persist data, interactions, and agent
  state.
- **Implementation:** Async SQLAlchemy with one engine per event loop
  (`src/db/`), Alembic migrations, SQLite by default, Postgres in
  `docker-compose.yml`. Every tool call writes an audit row; paid calls record
  their settlement reference.

**9. Rate limiting and x402 monetization**
- **Description:** Per-agent rate limits that fail closed, plus per-call USDC
  payments through the x402 protocol.
- **Implementation:** `src/app/governance.py` enforces sliding-window limits
  keyed by agent identity. `src/app/payments.py` builds x402 "exact" payment
  requirements, verifies the `X-PAYMENT` payload with a facilitator, and audits
  the settlement before the tool runs.

**10. MCP client application**
- **Description:** An MCP client that demonstrates programmatic use
  with custom orchestration.
- **Implementation:** `client/demo.py` is a plain-Python client (no LLM, no
  framework) that runs the full HITL workflow over the in-memory transport,
  with `--auto` for demos and CI.

**11. Docker and decentralized deployment**
- **Description:** Containerized server and decentralized cloud deployment.
- **Implementation:** Multi-stage Dockerfile (non-root, digest-pinned bases),
  a hardened compose stack (read-only filesystem, dropped capabilities,
  resource limits), and a Flux deployment variant in `deploy/flux/`.

**12. Code quality and CI**
- **Description:** Code quality tools including pre-commit hooks,
  linting, formatting, and a CI pipeline.
- **Implementation:** Ruff lint + format, `.pre-commit-config.yaml`, and
  `.github/workflows/ci.yml` running lint, tests with migrations, evals, and a
  Docker build on every push and pull request, with actions pinned to commit
  SHAs and Dependabot keeping them current.

## Setup Instructions

### Prerequisites

- Python 3.14+
- [uv](https://github.com/astral-sh/uv) for dependency management
- Docker (optional, for the compose stack)

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/pqcsig1/SacMCP.git
   cd SacMCP
   ```

2. Install dependencies using uv:

   ```bash
   uv sync
   ```

3. Set up environment variables:

   ```bash
   cp .env.sample .env
   ```

   The server runs with no keys at all; every variable below is optional and
   unlocks a specific capability.

4. Apply database migrations:

   ```bash
   uv run alembic upgrade head
   ```

### Environment Variables

| Variable | Purpose | Where to get it |
| --- | --- | --- |
| `DATABASE_URL` | Audit log storage. SQLite by default; use `postgresql+asyncpg://...` in production. | Self-managed |
| `RATE_LIMIT_REQUESTS_PER_MINUTE` | Per-agent limit, enforced fail-closed. Default 60. | Self-managed |
| `TAVILY_API_KEY` | Live web discovery in `research_protocols`. | [app.tavily.com](https://app.tavily.com/) |
| `GOOGLE_API_KEY` | YouTube transcription and the evaluation judge. | [aistudio.google.com](https://aistudio.google.com/app/apikey) |
| `X402_ENABLED`, `X402_PAY_TO`, `X402_FACILITATOR_URL` | x402 monetization: receiving wallet and facilitator for payment verification. | An x402 facilitator (for example Coinbase's) |
| `OPIK_API_KEY`, `OPIK_WORKSPACE`, `OPIK_PROJECT_NAME` | Opik tracing of tool calls. | [comet.com/opik](https://www.comet.com/docs/opik/) |

**Important:** never commit your `.env` file, and rotate keys regularly.
`.env.sample` contains fake values only.

## Running the Server

All commands below run from the repository root (`python -m client.demo`
resolves the `client` package from the current directory). From anywhere else,
prefix with `uv run --directory /path/to/SacMCP ...`.

### As a command-line tool

```bash
# stdio (for MCP clients)
uv run python -m src.server

# streamable HTTP (for remote deployments)
uv run python -m src.server --transport streamable-http --port 8000
```

The MCP endpoint is served at `http://localhost:8000/mcp`. Local runs bind to
`127.0.0.1`; the Docker image binds `0.0.0.0` so the published port is
reachable.

### Example queries

```bash
# Interactive HITL client: research, selection, confirmation, guidance
uv run python -m client.demo

# Non-interactive run of the full workflow
uv run python -m client.demo --use-case "monetize an MCP endpoint with USDC" --auto
```

Example tool calls, as issued by an MCP client:

- Research: `research_protocols(query="checkout with delegated payments")`
- Emerging protocols: `research_protocols(query="new checkout protocols", include_web=True)`
- Decision aid: `select_protocol(use_case="agent checkout with delegated payments", requirements="signed requests, Stripe ecosystem")`
- Guidance: `get_security_recommendations(protocol_id="acp")`
- Transcription: `transcribe_youtube(url="https://www.youtube.com/watch?v=...")`

### Other commands

```bash
make migrate      # apply database migrations
make evals        # 28-sample accuracy harness (optional LLM judge)
make demo         # interactive client demo
make docker-up    # Postgres + server on port 8000
make check        # ruff format + lint
make test         # pytest suite
```

## Connecting from an MCP Client

Add this to your project-level MCP settings (for example `.cursor/mcp.json`).
It uses relative paths, loads keys from your `.env` file, and is safe to
commit:

```json
{
  "mcpServers": {
    "sac-agent": {
      "command": "uv",
      "args": ["run", "python", "-m", "src.server"],
      "cwd": "${workspaceFolder}",
      "env": {
        "ENV_FILE_PATH": "${workspaceFolder}/.env"
      }
    }
  }
}
```

For a hosted deployment over streamable HTTP:

```json
{
  "mcpServers": {
    "sac-agent": {
      "url": "https://your-domain/mcp"
    }
  }
}
```

## Discoverability

The HTTP transport serves four standards-based discovery documents that teach
agents what this server is, who backs each protocol, and how to connect:

- `/llms.txt` — the primer (per [llmstxt.org](https://llmstxt.org)): who, what,
  where, and how for all eight protocols, the four tools, connection details,
  and the security posture. Source lives at `llms.txt`.
- `/.well-known/agent-card.json` — an A2A 1.0 agent card (IANA-registered
  well-known URI) declaring the server's identity, provider, and skills. Source
  lives at `.well-known/agent-card.json`; edit the `url` when you deploy.
- `/mcp/server-card` — an MCP Server Card per
  [SEP-2127](https://modelcontextprotocol.io/seps/2127-mcp-server-cards) (Final
  on the Extensions Track; the extension repo still labels it experimental),
  served as `application/mcp-server-card+json` with CORS, `Cache-Control`, and
  `ETag` revalidation. This is the location the spec reserves for a server's
  card, `<streamable-http-url>/server-card`: identity, version, and the
  streamable-HTTP endpoint. Tools, resources, and prompts are deliberately left
  to runtime listing, and the spec tells clients to prefer live
  `server/discover` values where the two disagree. Source lives at
  `server-card.json`; edit `remotes[].url` when you deploy.
- `/.well-known/ai-catalog.json` — the AI Catalog behind domain-level discovery:
  a client pointed at the host fetches the catalog and follows its entry to the
  server card. Source lives at `.well-known/ai-catalog.json`; edit the entry
  `url` when you deploy.

Not served: `/.well-known/mcp.json`. No specification defines that path.
SEP-2127 considered a `.well-known` card location and rejected it in favour of
`<streamable-http-url>/server-card`; `.well-known` stays reserved for site-wide
documents such as the AI Catalog and OAuth metadata.

## Testing

```bash
make check   # ruff format + lint
make test    # pytest suite (scoring, limiter, audit, x402, URL validation, Tavily normalization)
make evals   # 28-sample accuracy harness with optional LLM judge
```

CI runs the same suite on every push and pull request, plus a Docker build.
Install the pre-commit hooks with `uv run pre-commit install`.

## Security

> ⚠️ **Security warning**
>
> This MCP server can make outbound calls (Tavily, Gemini, an x402 facilitator)
> and writes an audit log of every tool call. To run it safely:
>
> 1. **Never** commit or share your `.env` file, and rotate keys often.
> 2. Run the server inside the provided **Docker container** to isolate it from
>    your host OS.
> 3. Keep **rate limiting** on in production; it fails closed by design.
> 4. Review `src/tools/` to understand exactly which capabilities the LLM is
>    being granted.

The server exposes two read-only resources with security content:
`guide://mcp-hardening` (the baseline hardening guide and pre-launch checklist)
and `protocol://catalog` (the full protocol catalog). Per-protocol guidance is
also available through `get_security_recommendations`.

The streamable-http transport has no built-in authentication. For public
deployments, put the endpoint behind an authenticating gateway (an OAuth2 proxy
or your platform's equivalent). x402 payment gating verifies payment, not
caller identity.

## Troubleshooting

**`GOOGLE_API_KEY not set`** — YouTube transcription and the eval judge need a
Gemini key. Everything else works without it.

**`payment_required` errors** — x402 gating is enabled and the tool is in
`X402_PAID_TOOLS`. Pay the advertised amount and retry with the `X-PAYMENT`
header, or disable `X402_ENABLED`.

**`rate limit exceeded`** — the per-agent window is spent. Limits fail closed;
raise `RATE_LIMIT_REQUESTS_PER_MINUTE` if legitimate traffic needs headroom.

**Migration failure on container start** — the entrypoint aborts instead of
running against a mismatched schema. Check `DATABASE_URL` connectivity and run
`alembic upgrade head` manually to see the error.

## Contributing

Issues and pull requests are welcome. Install the pre-commit hooks with
`uv run pre-commit install`, and run `make check` and `make test` before
submitting. Never include real keys in a PR.

## License

MIT — see [LICENSE](LICENSE).
