.PHONY: install migrate import test run lint

install:
	uv sync

migrate:
	uv run alembic upgrade head

import:
	uv run python scripts/explore_excel.py

test:
	uv run pytest

run:
	uv run uvicorn sistema_contable.interfaces.api.main:app --reload

lint:
	uv run ruff check .
