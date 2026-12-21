# Local development uses Python 3.15, the Lambda runtime.
PY ?= python3.15

install:
	$(PY) -m pip install --require-hashes -r requirements-dev.txt

format:
	isort src tests
	black -S --line-length 120 src tests

# Same checks as CI. They do not change files.
lint:
	isort --check-only --diff src tests
	black -S --line-length 120 --check --diff src tests
	flake8 --max-line-length 120 src tests
	mypy -p src

test:
	PYTHONPATH=src pytest tests

# Lambda package for arm64 in infra/app/build/package.
build:
	./scripts/build.sh

ci: lint test
