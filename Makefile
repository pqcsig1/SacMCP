.PHONY: install run test lint format check migrate docker-build docker-up docker-down docker-logs

install: # Install dependencies into .venv from uv.lock.
	uv sync

run: # Start the MCP server over stdio.
	uv run python -m src.server

test: # Run the test suite.
	uv run pytest

lint: # Auto-fix lint issues.
	uv run ruff check --fix .

format: # Auto-format code.
	uv run ruff format .

check: # Check formatting and lint without changing files.
	uv run ruff format --check .
	uv run ruff check .

migrate: # Apply database migrations to DATABASE_URL (SQLite by default).
	uv run alembic upgrade head

evals: # Run the protocol-selection evaluation harness.
	uv run python -m evals.run_evals

demo: # Run the interactive client demo against the server (add --auto for non-interactive).
	uv run python -m client.demo

docker-build: # Build the server image.
	docker build -t sacmcp-server .

docker-up: # Start PostgreSQL and the server.
	docker compose up -d --build

docker-down: # Stop the compose stack.
	docker compose down

docker-logs: # Tail server logs.
	docker compose logs -f mcp-server
