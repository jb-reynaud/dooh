.PHONY: install install-full start stop restart logs clean help backend-shell backend-test backend-migrate db-init db-migrate db-upgrade db-downgrade db-seed

## Installation & Setup
install: ## Install project dependencies only
	@echo "Installing frontend dependencies..."
	cd frontend && npm install
	@echo "Frontend dependencies installed!"
	@echo ""
	@echo "Pulling Docker images..."
	docker-compose pull postgres
	@echo ""
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo ""
	@echo "✅ Installation complete!"
	@echo ""
	@echo "Next steps:"
	@echo "  1. Run 'make start' to start services"
	@echo "  2. Run 'make db-setup' to initialize database with sample data"

install-full: install start db-setup ## Full installation with database setup
	@echo ""
	@echo "🎉 Full installation complete!"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend API: http://localhost:5005"

## Docker Services
start: ## Start all services (Docker)
	@echo "Starting services..."
	docker-compose up --build -d
	@echo "Services started!"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend API: http://localhost:5005"
	@echo "PostgreSQL: localhost:5432"

stop: ## Stop all services
	@echo "Stopping services..."
	docker-compose down
	@echo "Services stopped!"

restart: ## Restart all services
	@echo "Restarting services..."
	docker-compose restart
	@echo "Services restarted!"

logs: ## View logs from all services
	docker-compose logs -f

clean: ## Stop services and remove volumes
	@echo "Cleaning up..."
	docker-compose down -v
	@echo "Cleanup complete!"

## Backend Development
backend-shell: ## Access backend container shell
	docker-compose exec backend /bin/bash

backend-test: ## Run backend tests
	@echo "Running backend tests..."
	cd backend && pytest -v

backend-test-cov: ## Run backend tests with coverage
	@echo "Running backend tests with coverage..."
	cd backend && pytest --cov=. --cov-report=html --cov-report=term
	@echo "Coverage report: backend/htmlcov/index.html"

## Database Migrations
db-init: ## Initialize migrations (first time only)
	docker-compose exec backend flask db init
	@echo "Migration repository initialized!"

db-migrate: ## Create a new migration
	@read -p "Enter migration message: " msg; \
	docker-compose exec backend flask db migrate -m "$$msg"

db-upgrade: ## Apply pending migrations
	docker-compose exec backend flask db upgrade
	@echo "Database upgraded!"

db-downgrade: ## Rollback last migration
	docker-compose exec backend flask db downgrade
	@echo "Database downgraded!"

db-reset: ## Reset database (development only!)
	@echo "WARNING: This will delete all data!"
	@read -p "Are you sure? (y/N): " confirm; \
	if [ "$$confirm" = "y" ]; then \
		docker-compose exec backend python init_db.py reset; \
		echo "Database reset complete!"; \
	else \
		echo "Aborted."; \
	fi

db-setup: ## Initialize database with migrations and sample data
	@echo "🔧 Setting up database..."
	@echo "Waiting for services to be ready..."
	@sleep 5
	@echo "Running migrations..."
	@docker-compose exec -T backend flask db upgrade || docker-compose exec -T backend python init_db.py init
	@echo "✅ Database initialized!"
	@echo ""
	@echo "🌱 Seeding database with sample data..."
	@docker-compose exec -T backend python seed.py
	@echo "✅ Database setup complete!"

## Database Seeding
db-seed: ## Seed database with fake data (clears existing data)
	@echo "🌱 Seeding database..."
	docker-compose exec backend python seed.py
	@echo "✅ Seeding complete!"

db-seed-keep: ## Seed database without clearing existing data
	@echo "🌱 Seeding database (keeping existing data)..."
	docker-compose exec backend python seed.py --no-clear
	@echo "✅ Seeding complete!"

db-seed-custom: ## Seed with custom counts (usage: make db-seed-custom USERS=20 DOOHS=30 CAMPAIGNS=50)
	@echo "🌱 Seeding database with custom counts..."
	docker-compose exec backend python seed.py --users=$(or $(USERS),10) --doohs=$(or $(DOOHS),15) --campaigns=$(or $(CAMPAIGNS),25)
	@echo "✅ Seeding complete!"

## Setup & Testing
setup-hooks: ## Install Git hooks (Husky)
	@echo "Installing Git hooks..."
	npm install
	@echo "✅ Git hooks installed!"

test-all: ## Run all tests (backend + frontend lint)
	@echo "Running all tests..."
	make backend-test
	cd frontend && npm run lint
	@echo "✅ All tests passed!"

check-github: ## Verify GitHub templates configuration
	@./check-github-config.sh

## Help
.DEFAULT_GOAL := help
help: ## Show this help message
	@echo "DOOH Platform - Available Commands"
	@echo ""
	@grep -E '(^[a-zA-Z_-]+:.*?##.*$$)|(^##)' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[32m%-30s\033[0m %s\n", $$1, $$2}' | sed -e 's/\[32m##/[33m/'
.PHONY: help