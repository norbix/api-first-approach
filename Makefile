.DEFAULT_GOAL := help

# -----------------------------
# OS detection
# -----------------------------
ifeq ($(OS),Windows_NT)
    PYTHON = .venv/Scripts/python
    PATH_SEP = ;
else
    PYTHON = .venv/bin/python
    PATH_SEP = :
endif

# -----------------------------
# Project config
# -----------------------------
COVERAGE_DIR := coverage-reports

# -----------------------------
# Dependency management
# -----------------------------
.PHONY: install update

install:
	poetry install
	@echo "Dependencies installed via Poetry"

update:
	poetry update
	@echo "Dependencies updated and poetry.lock refreshed"

# -----------------------------
# Help
# -----------------------------
.PHONY: help

help:
	@echo "Available targets:"
	@echo ""
	@echo "Development (Poetry):"
	@echo "  make install        Install dependencies"
	@echo "  make update         Update dependencies"
	@echo "  make test           Run unit tests"
	@echo "  make coverage       Run coverage"
	@echo "  make lint           Run flake8"
	@echo "  make lint-fix       Auto-format code"
	@echo "  make clean          Remove caches"
	@echo ""
	@echo "Deployment:"
	@echo "  make export-requirements     Export requirements.txt file"

# -----------------------------
# Tests
# -----------------------------
.PHONY: test

test:
	@echo "Running tests..."
	poetry run pytest

# -----------------------------
# Coverage
# -----------------------------
.PHONY: coverage

coverage:
	@echo "Running coverage..."
	poetry run pytest --cov=src --cov-report=term --cov-report=html:$(COVERAGE_DIR)

# -----------------------------
# Lint
# -----------------------------
.PHONY: lint

lint:
	@echo "Running flake8..."
	poetry run flake8 src tests

# -----------------------------
# Format
# -----------------------------
.PHONY: lint-fix

lint-fix:
	@echo "Formatting code..."
	poetry run autopep8 --in-place --recursive .
	poetry run flake8 src tests


# -----------------------------
# Export requirements
# -----------------------------
.PHONY: export-requirements

export-requirements:
	@echo "Exporting requirements.txt..."
	poetry export -f requirements.txt \
		--output requirements.txt \
		--without-hashes \
		--only main
	@echo "requirements.txt generated"

# -----------------------------
# Clean
# -----------------------------
.PHONY: clean

clean:
	rm -rf .venv
	rm -rf .pytest_cache
	rm -rf $(COVERAGE_DIR)
	rm -rf __pycache__
	rm -rf build dist *.egg-info
	rm -f requirements.txt requirements-dev.txt
	@echo "Cleaned project"