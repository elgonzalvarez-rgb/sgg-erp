.PHONY: up down logs backend-test backend-lint frontend-lint frontend-build check

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f

backend-test:
	cd backend && pytest

backend-lint:
	cd backend && ruff check .

frontend-lint:
	cd frontend-react && npm run lint

frontend-build:
	cd frontend-react && npm run build

check: backend-lint backend-test frontend-lint frontend-build
