.PHONY: help install migrate seed reset-account clear-contracts dev backend frontend test lint typecheck check

help:
	@echo "install   Instala as dependências do backend e do frontend"
	@echo "migrate   Aplica as migrações do banco (Alembic)"
	@echo "seed      Popula o banco com contratos de exemplo"
	@echo "reset-account  Apaga a conta e as sessões (volta ao cadastro)"
	@echo "clear-contracts  Apaga todos os contratos de exemplo"
	@echo "dev       Sobe backend (8000) e frontend (5173) juntos"
	@echo "backend   Sobe apenas a API com reload"
	@echo "frontend  Sobe apenas a interface"
	@echo "test      Executa os testes do backend e do frontend"
	@echo "lint      Executa ruff, eslint e typecheck"
	@echo "check     Roda lint, testes e build do frontend"

install:
	cd backend && python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
	cd frontend && npm install

migrate:
	cd backend && .venv/bin/alembic upgrade head

seed: migrate
	cd backend && .venv/bin/python -m app.seed

reset-account:
	cd backend && .venv/bin/python -m app.manage reset-account

clear-contracts:
	cd backend && .venv/bin/python -m app.manage clear-contracts

backend:
	cd backend && .venv/bin/uvicorn app.main:app --reload

frontend:
	cd frontend && npm run dev

dev:
	./scripts/dev.sh

test:
	cd backend && .venv/bin/pytest
	cd frontend && npm test

lint:
	cd backend && .venv/bin/ruff check .
	cd frontend && npm run lint
	cd frontend && npm run typecheck

check: lint test
	cd frontend && npm run build
