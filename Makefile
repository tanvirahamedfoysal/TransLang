.PHONY: install test clean

install:
	uv sync --extra dev

test:
	uv run pytest

clean:
	rm -rf .pytest_cache .ruff_cache dist src/translang.egg-info
