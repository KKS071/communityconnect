# One command per job (final milestone handout 4a and 7; docs/plans/backend-plan.md task 11).
# Prerequisites: Python 3.12, Docker with Compose v2, make; Node 22 once the page (web/) exists.
# Settings for `run`, `dev` and `demo-data` come from .env (copy .env.example); the tests do not
# read .env, so a demo setting such as COMMUNITYCONNECT_DEMO_MODE never changes a test run.

PYTHON ?= python3
VENV := .venv
PY := $(VENV)/bin/python
LOAD_ENV := set -a; if [ -f .env ]; then . ./.env; fi; set +a;

.PHONY: check install db setup-db run dev test test-backend test-page report report-open demo-data demo-admin mutation openapi migrate migrate-status

check:  ## Check the prerequisites and how far the setup has got (read-only)
	@bash scripts/check_setup.sh

install:  ## Python venv and requirements; page dependencies once package-lock.json exists
	$(PYTHON) -m venv $(VENV)
	$(PY) -m pip install -r requirements.txt
	@if [ -f package-lock.json ]; then npm ci; else echo "No package-lock.json yet: page dependencies skipped."; fi

db:  ## Start PostgreSQL in Docker and wait until it accepts connections
	docker compose up -d db
	@until docker compose exec -T db pg_isready -U postgres >/dev/null 2>&1; do sleep 1; done

setup-db: db  ## Create the schema named in .env (default public) and apply the Liquibase migrations
	@$(LOAD_ENV) s="$${COMMUNITYCONNECT_DB_SCHEMA:-public}"; \
	  echo "$$s" | grep -Eq '^[A-Za-z_][A-Za-z0-9_]*$$' || { echo "Invalid COMMUNITYCONNECT_DB_SCHEMA: $$s"; exit 1; }; \
	  docker compose exec -T db psql -U postgres -d communityconnect -v ON_ERROR_STOP=1 -q \
	    -c "CREATE SCHEMA IF NOT EXISTS $$s;" && echo "Schema $$s is ready."
	$(MAKE) migrate

run: db  ## Build the page (if it exists) and start the API; the page is at http://localhost:8000/app/
	@if [ -f package.json ]; then npm run build; fi
	$(LOAD_ENV) $(VENV)/bin/uvicorn app.main:app

dev: db  ## API with auto-reload
	$(LOAD_ENV) $(VENV)/bin/uvicorn app.main:app --reload

test: test-backend test-page  ## All backend tests with the coverage gate, then the page tests

test-backend: db
	$(PY) -m pytest --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=80

test-page:
	@if [ -f package.json ]; then npm run coverage; else echo "No page yet (web/): page tests skipped."; fi

report: db  ## Run every test and build one Allure report (backend and page) in allure-report/
	rm -rf allure-results allure-report
	-$(PY) -m pytest -p tests.allure_labels --alluredir=allure-results
	-ALLURE=1 npx vitest run
	npx allure generate allure-results
	@echo "Report: allure-report/index.html (open it with: make report-open)"

report-open:  ## Serve the last Allure report in the browser
	npx allure open allure-report

demo-data: db  ## Load the demo data into an empty schema and print the users
	$(LOAD_ENV) $(PY) scripts/load_demo_data.py

demo-admin:  ## Optional: add the ADMIN demo user (id 9) for the estate overview (demo mode, fake processor)
	$(LOAD_ENV) $(PY) scripts/add_demo_admin.py

mutation:  ## Mutation run (needs requirements-mutation.txt; Rust on Intel Macs)
	$(PY) -m pip install -r requirements-mutation.txt
	$(VENV)/bin/mutmut run; $(VENV)/bin/mutmut results

openapi:  ## Export the OpenAPI document to docs/openapi.json
	$(LOAD_ENV) $(PY) scripts/export_openapi.py

# Operators provision a non-public COMMUNITYCONNECT_DB_SCHEMA before running Liquibase.
migrate: db  ## Apply the shared Liquibase changelog to the local database
	docker compose --profile tools run --rm --build liquibase update

migrate-status: db  ## List pending changesets for the local database
	docker compose --profile tools run --rm --build liquibase status --verbose
