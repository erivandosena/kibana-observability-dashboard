.PHONY: help generate validate deploy clean

ENVS := docker-prod docker-staging docker-dev
TEMPLATE := dashboards/templates/vm-dashboard-template.ndjson.j2

help:
	@echo "🔧 Comandos disponíveis:"
	@echo "  make generate    - Gera dashboards para todos os ambientes"
	@echo "  make validate    - Valida arquivos NDJSON"
	@echo "  make deploy ENV=docker-prod - Deploy dashboard para ambiente"
	@echo "  make clean       - Remove arquivos gerados"

generate:
	@echo "Gerando dashboards..."
	@for env in $(ENVS); do \
		python3 scripts/generate_dashboard.py \
			$(TEMPLATE) \
			configs/$${env}.yaml \
			dashboards/$${env%-*}/vm-dashboard-$${env}-geo.ndjson; \
	done

validate:
	@echo "🔍 Validando dashboards..."
	@for file in dashboards/*/*.ndjson; do \
		echo "Validando: $$file"; \
		jq empty $$file || exit 1; \
	done
	@echo "Todos os arquivos válidos"

deploy:
	@if [ -z "$(ENV)" ]; then \
		echo "Erro: Especifique o ambiente com ENV=docker-prod"; \
		exit 1; \
	fi
	@echo "Fazendo deploy: $(ENV)"
	@bash scripts/deploy_dashboard.sh dashboards/production/vm-dashboard-$(ENV)-geo.ndjson

clean:
	@echo "🧹 Limpando arquivos gerados..."
	@find dashboards -name "*.ndjson.bak" -delete
	@echo "Limpeza concluída"
