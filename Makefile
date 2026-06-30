.PHONY: install playground run test lint clean

install:
	uv sync --link-mode=copy

playground:
	uv run adk web app --host 127.0.0.1 --port 18081 --reload_agents

run:
	uv run python -m app.fast_api_app

test:
	uv run pytest tests/unit

lint:
	uv run ruff check app

clean:
	rm -rf .venv __pycache__ .pytest_cache .ruff_cache
