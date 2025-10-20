.PHONY: install start stop restart logs clean backend-shell backend-test backend-test-cov \
        db-init db-migrate db-upgrade db-downgrade db-reset db-setup db-seed db-seed-keep \
        setup-hooks test-all help

.DEFAULT_GOAL := help

## Installation
install: ## Install dependencies (using Docker)
	docker-compose pull
	docker-compose build

## Services
start: ## Start all services
	docker-compose up --build -d

stop: ## Stop all services
	docker-compose down

restart: ## Restart all services
	docker-compose restart

logs: ## View service logs
	docker-compose logs -f

clean: ## Stop services and remove volumes
	docker-compose down -v

## Backend
backend-shell: ## Access backend shell
	docker-compose exec backend /bin/bash

backend-test: ## Run tests
	docker-compose exec backend pytest -v

backend-test-cov: ## Run tests with coverage
	docker-compose exec backend pytest --cov=. --cov-report=html --cov-report=term

## Database
db-init: ## Initialize migrations
	docker-compose exec backend flask db init

db-migrate: ## Create migration
	@read -p "Enter migration message: " msg; \
	docker-compose exec backend flask db migrate -m "$$msg"

db-upgrade: ## Apply migrations
	docker-compose exec backend flask db upgrade

db-downgrade: ## Rollback migration
	docker-compose exec backend flask db downgrade

db-reset: ## Reset database (WARNING: deletes all data)
	@read -p "Are you sure? (y/N): " confirm; \
	[ "$$confirm" = "y" ] && docker-compose exec backend python init_db.py reset || echo "Aborted"

db-setup: ## Initialize database with sample data
	@sleep 5
	@docker-compose exec -T backend flask db upgrade || docker-compose exec -T backend python init_db.py init
	@docker-compose exec -T backend python seed.py

db-seed: ## Seed database (clears existing data)
	docker-compose exec backend python seed.py

db-seed-keep: ## Seed database (keep existing data)
	docker-compose exec backend python seed.py --no-clear

## Testing
setup-hooks: ## Install Git hooks
	npm install

test-all: ## Run all tests
	make backend-test
	cd frontend && npm run lint

## Help
help: ## Show available commands
	@grep -E '(^[a-zA-Z_-]+:.*?##.*$$)|(^##)' $(MAKEFILE_LIST) | \
	awk 'BEGIN {FS = ":.*?## "}; {printf "\033[32m%-20s\033[0m %s\n", $$1, $$2}' | \
	sed -e 's/\[32m##/[33m/'