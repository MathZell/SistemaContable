.PHONY: install migrate import test run lint frontend-install frontend-run frontend-build frontend-lint

install:
	uv sync

migrate:
	uv run alembic upgrade head

import:
	uv run python scripts/importar.py

test:
	uv run pytest

run:
	uv run uvicorn sistema_contable.interfaces.api.main:app --reload

lint:
	uv run ruff check .

frontend-install:
	cd frontend && npm install

frontend-run:
	cd frontend && npm run dev

frontend-build:
	cd frontend && npm run build

frontend-lint:
	cd frontend && npm run lint
