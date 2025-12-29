run:
	uvicorn app.main:app --reload --port 8000

test:
	pytest

db-up:
	docker compose up -d

db-down:
	docker compose down

migrate:
	alembic upgrade head

mk-migration:
	alembic revision --autogenerate -m "$(m)"
