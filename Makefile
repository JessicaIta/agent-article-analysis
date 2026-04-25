# Variáveis
DOCKER_COMPOSE = docker compose

.PHONY: setup run test down evaluate


setup:
	@echo "Iniciando setup do projeto..."
	$(DOCKER_COMPOSE) up -d --build
	@echo "Aguardando containers e iniciando ingestão..."
	sleep 10
	$(DOCKER_COMPOSE) exec api python -m app.scripts.ingest_papers

run:
	$(DOCKER_COMPOSE) up -d
	@echo "API rodando em http://localhost:8000"

test:
	$(DOCKER_COMPOSE) exec api pytest tests/test_api.py -v

evaluate:
	$(DOCKER_COMPOSE) exec api python app/scripts/run_examples.py


down:
	$(DOCKER_COMPOSE) down