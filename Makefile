# Makefile for ETL Pipeline Project

.PHONY: help install test lint clean setup run-dag docs

# Default target
help:
	@echo "ETL Pipeline Project - Available commands:"
	@echo ""
	@echo "  install    - Install project dependencies"
	@echo "  setup      - Set up Airflow environment"
	@echo "  test       - Run all tests"
	@echo "  lint       - Run code linting"
	@echo "  clean      - Clean up generated files"
	@echo "  run-dag    - Run DAG manually"
	@echo "  docs       - Generate documentation"
	@echo "  help       - Show this help message"

# Install dependencies
install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt
	@echo "✓ Dependencies installed"

# Set up Airflow environment
setup:
	@echo "Setting up Airflow environment..."
	python scripts/setup_airflow.py
	@echo "✓ Airflow environment set up"

# Run tests
test:
	@echo "Running tests..."
	python scripts/run_tests.py
	@echo "✓ Tests completed"

# Run linting
lint:
	@echo "Running code linting..."
	flake8 Building_an_ETL_pipeline.py Building_an_ETL_pipeline_improved.py tests/
	@echo "✓ Linting completed"

# Clean up generated files
clean:
	@echo "Cleaning up..."
	rm -rf __pycache__/
	rm -rf */__pycache__/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf airflow/
	rm -f .coverage
	@echo "✓ Cleanup completed"

# Run DAG manually
run-dag:
	@echo "Running DAG manually..."
	airflow dags test aleksej_polozov_bel8894_my_dag $(shell date +%Y-%m-%d)
	@echo "✓ DAG execution completed"

# Generate documentation
docs:
	@echo "Generating documentation..."
	@echo "Documentation is available in docs/ directory"
	@echo "✓ Documentation ready"

# Development setup
dev-setup: install setup
	@echo "✓ Development environment ready"

# Full test suite
test-full: lint test
	@echo "✓ Full test suite completed"

# Quick start
quick-start: dev-setup
	@echo "✓ Quick start completed"
	@echo "Next steps:"
	@echo "1. Edit .env file with your configuration"
	@echo "2. Start Airflow: airflow webserver --port 8080"
	@echo "3. Start scheduler: airflow scheduler"
	@echo "4. Open http://localhost:8080" 