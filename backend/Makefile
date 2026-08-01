.PHONY: help dev migrate seed test build deploy

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

dev:  ## Run development server
	python manage.py runserver 0.0.0.0:8000 --settings=config.settings.dev

migrate:  ## Run database migrations
	python manage.py makemigrations
	python manage.py migrate --settings=config.settings.dev

seed:  ## Seed database with default data
	python scripts/seed.py

test:  ## Run tests
	pytest --cov=apps --cov-report=term-missing

build:  ## Build Docker images (run from project root)
	cd .. && docker-compose build

deploy:  ## Deploy with Docker Compose (run from project root)
	cd .. && docker-compose up -d
