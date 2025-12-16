# Caminho do venv
VENV_DIR := .venv
PYTHON := $(VENV_DIR)/bin/python
PIP := $(VENV_DIR)/bin/pip
MANAGE := $(PYTHON) manage.py

.PHONY: demo help env db-up migrate demo-data run down reset-db

demo: env db-up migrate demo-data run

help:
	@echo "Comandos disponíveis:"
	@echo "  make              -> cria ambiente, sobe banco, migra, cria dados de demo e roda o servidor"
	@echo "  make env          -> cria venv, instala deps e cria .env padrão"
	@echo "  make db-up        -> sobe somente o Postgres via docker compose"
	@echo "  make migrate      -> roda as migrações"
	@echo "  make demo-data    -> cria usuários/eventos de demonstração"
	@echo "  make run          -> roda o servidor Django em 0.0.0.0:8000"
	@echo "  make down         -> derruba o Postgres"
	@echo "  make reset-db     -> derruba o Postgres e apaga os dados (volume)"
env: $(VENV_DIR)/bin/activate

$(VENV_DIR)/bin/activate: requirements.txt
	python -m venv $(VENV_DIR)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@if [ ! -f .env ]; then \
		echo "Criando .env de desenvolvimento padrão..."; \
		echo "SECRET_KEY=dev-secret-key-trocar-depois" > .env; \
		echo "DEBUG=True" >> .env; \
		echo "" >> .env; \
		echo "DB_NAME=sgea" >> .env; \
		echo "DB_USER=sgea" >> .env; \
		echo "DB_PASSWORD=sgea" >> .env; \
		echo "DB_HOST=localhost" >> .env; \
		echo "DB_PORT=5432" >> .env; \
		echo "" >> .env; \
		echo "EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend" >> .env; \
		echo "EMAIL_HOST=localhost" >> .env; \
		echo "EMAIL_PORT=1025" >> .env; \
		echo "EMAIL_USE_TLS=False" >> .env; \
		echo "EMAIL_HOST_USER=" >> .env; \
		echo "EMAIL_HOST_PASSWORD=" >> .env; \
		echo "DEFAULT_FROM_EMAIL=no-reply@sgea.local" >> .env; \
		echo ".env criado com sucesso."; \
	fi
	@echo "Ambiente virtual pronto."
db-up:
	docker compose up -d db
migrate:
	$(MANAGE) migrate
demo-data:
	$(MANAGE) shell < scripts/demo_data.py
run:
	@echo "Servidor disponível em http://localhost:8000"
	$(MANAGE) runserver 0.0.0.0:8000
down:
	docker compose down
reset-db:
	docker compose down -v
