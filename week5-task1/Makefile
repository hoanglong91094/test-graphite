.PHONY: run test format lint seed web-install web-dev web-build

WEB_DIR=frontend/ui

run: web-build
	python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

test:
	python -m pytest -q backend/tests

format:
	black .
	ruff check . --fix

lint:
	ruff check .

seed:
	python -c "import sys; sys.path.insert(0, '.'); from backend.app.db import apply_seed_if_needed; apply_seed_if_needed()"

web-install:
	npm --prefix $(WEB_DIR) install

web-dev:
	npm --prefix $(WEB_DIR) run dev

web-build:
	npm --prefix $(WEB_DIR) run build
