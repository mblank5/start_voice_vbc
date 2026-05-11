.PHONY: help install dev-up dev-down test lint fmt bench sandbox

help:
	@echo "install     通过 uv 安装依赖"
	@echo "dev-up      启动本地平台服务（tool-registry、state-center、prompt-center、langfuse）"
	@echo "dev-down    停止本地平台服务"
	@echo "test        运行单元测试"
	@echo "lint        ruff + mypy"
	@echo "fmt         ruff format"
	@echo "bench       热路径微基准测试"
	@echo "sandbox     使用默认场景运行 sandbox"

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
