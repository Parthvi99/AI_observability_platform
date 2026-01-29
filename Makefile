.PHONY: help install install-dev run dashboard test-data clean

help:
	@echo "AI Observability Platform - Make Commands"
	@echo ""
	@echo "Available commands:"
	@echo "  make install       - Install Python dependencies"
	@echo "  make install-dev   - Install Python and dashboard dependencies"
	@echo "  make run           - Start the backend server"
	@echo "  make dashboard     - Start the dashboard"
	@echo "  make test-data     - Generate test data"
	@echo "  make start         - Start both backend and dashboard"
	@echo "  make clean         - Clean build artifacts"
	@echo ""

install:
	uv venv
	. .venv/bin/activate && uv pip install -e .

install-dev:
	uv venv
	. .venv/bin/activate && uv pip install -e ".[dev]"
	cd dashboard && npm install

run:
	python -m template_mcp_server.src.main

dashboard:
	cd dashboard && npm run dev

test-data:
	python examples/generate_test_data.py

start:
	./start_platform.sh

clean:
	rm -rf .venv
	rm -rf dashboard/node_modules
	rm -rf dashboard/dist
	rm -rf *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
