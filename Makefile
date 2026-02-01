# Makefile for BOGO Finder - Cross-platform development commands

# Default target
.DEFAULT_GOAL := help

# Colors for output
YELLOW := \033[1;33m
GREEN := \033[1;32m
RED := \033[1;31m
NC := \033[0m # No Color

# Detect OS
UNAME_S := $(shell uname -s 2>/dev/null || echo "Windows")
ifeq ($(UNAME_S),Linux)
    DETECTED_OS := Linux
endif
ifeq ($(UNAME_S),Darwin)
    DETECTED_OS := macOS
endif
ifeq ($(UNAME_S),Windows)
    DETECTED_OS := Windows
endif

# Virtual environment paths
ifeq ($(DETECTED_OS),Windows)
    VENV_BIN := venv/Scripts
    PYTHON := $(VENV_BIN)/python.exe
    PIP := $(VENV_BIN)/pip.exe
else
    VENV_BIN := venv/bin
    PYTHON := $(VENV_BIN)/python
    PIP := $(VENV_BIN)/pip
endif

.PHONY: help setup install run test clean frontend build

help: ## Show this help message
	@echo "$(YELLOW)BOGO Finder Development Commands$(NC)"
	@echo "Platform: $(DETECTED_OS)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-15s$(NC) %s\n", $$1, $$2}'

setup: ## Set up the development environment
	@echo "$(YELLOW)Setting up BOGO Finder development environment...$(NC)"
	python setup.py

install: venv ## Install dependencies in virtual environment
	@echo "$(YELLOW)Installing dependencies...$(NC)"
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

venv: ## Create virtual environment
	@echo "$(YELLOW)Creating virtual environment...$(NC)"
	python -m venv venv

run: ## Run the BOGO Finder application
	@echo "$(YELLOW)Starting BOGO Finder...$(NC)"
	python run.py

dev: ## Run in development mode with auto-reload
	@echo "$(YELLOW)Starting BOGO Finder in development mode...$(NC)"
	$(PYTHON) main.py

test: ## Run tests
	@echo "$(YELLOW)Running tests...$(NC)"
	$(PYTHON) -m pytest tests/ -v

lint: ## Run linting
	@echo "$(YELLOW)Running linting...$(NC)"
	$(PYTHON) -m flake8 app/ --max-line-length=100
	$(PYTHON) -m black app/ --check

format: ## Format code
	@echo "$(YELLOW)Formatting code...$(NC)"
	$(PYTHON) -m black app/
	$(PYTHON) -m isort app/

frontend: ## Set up and run frontend (when implemented)
	@echo "$(YELLOW)Frontend setup will be added in next phase...$(NC)"

build: ## Build for production
	@echo "$(YELLOW)Building for production...$(NC)"
	$(PYTHON) -m pip install --upgrade build
	$(PYTHON) -m build

clean: ## Clean up generated files
	@echo "$(YELLOW)Cleaning up...$(NC)"
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

clean-all: clean ## Clean everything including virtual environment
	@echo "$(RED)Removing virtual environment...$(NC)"
	rm -rf venv/

env: ## Create .env file from template
	@if [ ! -f .env ]; then \
		echo "$(YELLOW)Creating .env file from template...$(NC)"; \
		cp env.example .env; \
		echo "$(GREEN).env file created. Please edit with your API keys.$(NC)"; \
	else \
		echo "$(GREEN).env file already exists.$(NC)"; \
	fi

check: ## Check system requirements
	@echo "$(YELLOW)Checking system requirements...$(NC)"
	@python --version
	@echo "Platform: $(DETECTED_OS)"
	@if [ -d "venv" ]; then echo "$(GREEN)✅ Virtual environment exists$(NC)"; else echo "$(RED)❌ Virtual environment missing$(NC)"; fi
	@if [ -f ".env" ]; then echo "$(GREEN)✅ .env file exists$(NC)"; else echo "$(RED)❌ .env file missing$(NC)"; fi
