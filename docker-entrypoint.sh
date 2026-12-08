#!/bin/sh
# Apply migrations, then hand off to the server. A failed migration aborts the
# start: running against a mismatched schema fails closed instead of silently.
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Starting SAC Agent MCP server..."
exec python -m src.server "$@"
