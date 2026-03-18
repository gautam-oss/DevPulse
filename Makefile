.PHONY: help install migrate run celery test lint format shell

help:
	@echo "DevPulse backend — available commands:"
	@echo "  make install     Install dev dependencies"
	@echo "  make migrate     Run migrations"
	@echo "  make run         Start Django dev server"
	@echo "  make celery      Start Celery worker"
	@echo "  make beat        Start Celery beat scheduler"
	@echo "  make test        Run tests with coverage"
	@echo "  make lint        Ruff lint check"
	@echo "  make format      Ruff auto-fix"
	@echo "  make shell       Django shell_plus"
	@echo "  make docker-up   Start all services via docker-compose"

install:
	pip install -r requirements/dev.txt

migrate:
	python manage.py makemigrations
	python manage.py migrate

run:
	python manage.py runserver

celery:
	celery -A config.celery worker --loglevel=info --concurrency=4

beat:
	celery -A config.celery beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler

test:
	pytest --cov=apps --cov-report=term-missing

lint:
	ruff check .

format:
	ruff check . --fix

shell:
	python manage.py shell_plus

docker-up:
	docker compose up --build

docker-down:
	docker compose down
