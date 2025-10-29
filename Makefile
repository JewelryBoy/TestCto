.PHONY: help install migrate makemigrations runserver test clean purge-rooms

help:
	@echo "Available commands:"
	@echo "  make install          - Install dependencies"
	@echo "  make migrate          - Run database migrations"
	@echo "  make makemigrations   - Create new migrations"
	@echo "  make runserver        - Run development server"
	@echo "  make test             - Run tests"
	@echo "  make clean            - Clean up Python cache files"
	@echo "  make purge-rooms      - Purge old rooms (default: 30 days)"

install:
	pip install -r requirements.txt

migrate:
	python manage.py migrate

makemigrations:
	python manage.py makemigrations

runserver:
	python manage.py runserver

test:
	python manage.py test

clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	find . -type d -name '*.egg-info' -exec rm -rf {} +

purge-rooms:
	python manage.py purge_old_rooms --days 30
