# SAC Agent MCP server image: multi-stage build, non-root runtime.
# Base images are pinned by digest; Dependabot's docker ecosystem keeps them current.

# ============================================
# Stage 1: dependency builder
# ============================================
FROM python:3.14.0-slim@sha256:0aecac02dc3d4c5dbb024b753af084cafe41f5416e02193f1ce345d671ec966e AS builder

# uv 0.13.12
COPY --from=ghcr.io/astral-sh/uv@sha256:9a080616fc96583cc7014041433121eec66b0e00d255a25b4d9ba81397716fbb /uv /usr/local/bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# Pin the interpreter for the build regardless of the base image's system python:
# uv builds against CPython 3.14.0 per .python-version (the dependency tree does
# not yet ship cp315 wheels).
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

# ============================================
# Stage 2: runtime
# ============================================
FROM python:3.14.0-slim@sha256:0aecac02dc3d4c5dbb024b753af084cafe41f5416e02193f1ce345d671ec966e AS runtime

# Non-root user: the server never needs elevated privileges.
RUN useradd --create-home --shell /usr/sbin/nologin sac

WORKDIR /app

COPY --from=builder --chown=sac:sac /app/.venv /app/.venv
COPY --chown=sac:sac pyproject.toml alembic.ini healthcheck.py ./
COPY --chown=sac:sac alembic/ ./alembic/
COPY --chown=sac:sac src/ ./src/
COPY --chown=sac:sac data/ ./data/
COPY --chown=sac:sac llms.txt server-card.json ./
COPY --chown=sac:sac .well-known/ ./.well-known/
COPY --chown=sac:sac docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh && mkdir -p /app/data && chown sac:sac /app/data

USER sac

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

# Healthy as soon as the MCP endpoint answers with any HTTP status.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "/app/healthcheck.py"]

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
# Bind 0.0.0.0 so the port mapping can reach the server; local runs default to 127.0.0.1.
CMD ["--transport", "streamable-http", "--host", "0.0.0.0", "--port", "8000"]
