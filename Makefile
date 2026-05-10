.PHONY: help install dev-up dev-down test lint fmt bench sandbox

help:
	@echo "install     install dependencies via uv"
	@echo "dev-up      start local platform services (tool-registry, state-center, prompt-center, langfuse)"
	@echo "dev-down    stop local platform services"
	@echo "test        run unit tests"
	@echo "lint        ruff + mypy"
	@echo "fmt         ruff format"
	@echo "bench       hot-path microbenchmarks"
	@echo "sandbox     run sandbox with default scenario"

install:
	uv sync --all-extras

dev-up:
	docker compose -f infra/docker-compose.dev.yml up -d

dev-down:
	docker compose -f infra/docker-compose.dev.yml down

test:
	uv run pytest -q

lint:
	uv run ruff check .
	uv run mypy packages agents harness

fmt:
	uv run ruff format .
	uv run ruff check . --fix

bench:
	uv run pytest -q --benchmark-only

sandbox:
	uv run python -m sandbox.runtime --scenario sandbox/scenarios/nav_complex_multi_turn.yaml
