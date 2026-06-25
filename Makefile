.PHONY: install run

install:
	uv sync

run:
	uv run python start_proxy.py
