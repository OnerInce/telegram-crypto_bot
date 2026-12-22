# Tools come from uv (pyproject.toml, uv.lock). Python 3.15 from .python-version.

install:
	uv sync --locked

format:
	uv run ruff format src tests
	uv run ruff check --fix src tests

# Same checks as CI. They do not change files.
lint:
	uv run ruff format --check src tests
	uv run ruff check src tests
	uv run ty check

test:
	uv run pytest

# Calls the real exchange APIs.
test-integration:
	uv run pytest -m integration

build:
	./scripts/build.sh

ci: lint test
