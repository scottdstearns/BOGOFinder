# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

BOGO Finder is a location-based grocery deal aggregator built with FastAPI (Python 3.13). It helps users find BOGO deals at nearby grocery stores (MVP: Publix in Florida), with email/SMS notifications. The scraper currently returns mock data — real scraping is not yet implemented.

## Commands

```bash
# Setup
python3 setup.py              # Automated setup (creates venv, installs deps, creates .env)
source venv/bin/activate       # Activate virtual environment

# Run
python main.py                 # Start server at http://localhost:8000 (with auto-reload)
python3 run.py                 # Alternative runner that handles venv activation

# Test
venv/bin/python -m pytest test_deals.py test_notifications.py test_gmail.py -v
# Note: test files are at project root, NOT in a tests/ directory
# (The Makefile `make test` targets tests/ which doesn't exist)

# Lint & Format
venv/bin/python -m flake8 app/ --max-line-length=100
venv/bin/python -m black app/ --check    # Check formatting
venv/bin/python -m black app/            # Auto-format
venv/bin/python -m isort app/            # Sort imports

# Makefile shortcuts
make run       # Run app
make dev       # Run with venv python directly
make lint      # flake8 + black --check
make format    # black + isort
make clean     # Remove __pycache__, .pytest_cache, build artifacts
```

## Architecture

**Layered service architecture with FastAPI dependency injection:**

```
main.py → FastAPI app, CORS, static file mount, DB init on startup
  └─ app/api/v1/api.py → Router aggregating all endpoint modules
       └─ app/api/v1/endpoints/{deals,stores,notifications,preferences}.py
            └─ app/services/{deal_service,location_service,notification_service,preference_service}.py
                 └─ app/models/database.py (SQLAlchemy ORM) + app/models/schemas.py (Pydantic)
                      └─ app/db/database.py (SQLite session factory)
```

**Key data flow for deal search:**
1. Endpoint receives search params → `DealService.search_deals()`
2. `LocationService.find_nearby_stores()` geocodes user address via Geopy, filters predefined Publix locations by distance
3. `PublixScraper.scrape_deals_for_store()` returns mock deals per store (in `app/scrapers/publix_scraper.py`)
4. Deals filtered by type/health/items, sorted by savings

**Two model layers:**
- `app/models/schemas.py` — Pydantic models for API request/response validation
- `app/models/database.py` — SQLAlchemy ORM models (Store, Deal, UserPreferences) for SQLite persistence

**Notifications:** Gmail SMTP (primary) or SendGrid (fallback) for email; Twilio for SMS. Sent as FastAPI background tasks. SMS is limited to top 3 healthy deals.

**Frontend:** Single-page app at `frontend/public/index.html` using Alpine.js for reactivity and Tailwind CSS for styling. Served as static files mounted at `/` by FastAPI.

## Configuration

All config via `.env` file (template: `env.example`). Loaded by `app/core/config.py` using Pydantic Settings. Key settings: `DATABASE_URL`, `EMAIL_SERVICE` (gmail/sendgrid), `DEFAULT_ADDRESS`, `DEFAULT_SEARCH_RADIUS_MILES`.

## Conventions

- All service methods are `async`
- Database sessions injected via `Depends(get_db)` in endpoints
- Services convert between ORM models and Pydantic schemas using `_convert_db_to_schema()` pattern
- Location fallback: defaults to Cocoa, FL coordinates if geocoding fails
- Healthy food detection uses keyword matching in `PublixScraper` (produce, organic, lean protein terms)
