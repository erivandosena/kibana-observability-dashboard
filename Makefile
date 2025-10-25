################################################################################
# Makefile: Automação de Dashboards Kibana
################################################################################
#
# DESCRIÇÃO:
#   Makefile para automação completa do ciclo de vida de dashboards Kibana:
#   geração a partir de templates, validação de sintaxe, deploy em ambientes
#   e limpeza de arquivos temporários.
#
# USO:
#   make [target] [VARIAVEL=valor]
#
# TARGETS DISPONÍVEIS:
#   help        Exibe esta mensagem de ajuda (padrão)
#   generate    Gera dashboards para todos os ambientes configurados
#   validate    Valida sintaxe NDJSON de todos os dashboards
#   deploy      Faz deploy de dashboard para ambiente específico
#   clean       Remove arquivos temporários e backups
#
# EXEMPLOS:
#   # Exibir ajuda
#   make help
#   make
#
#   # Gerar todos os dashboards
#   make generate
#
#   # Validar dashboards gerados
#   make validate
#
#   # Deploy para produção
#   make deploy ENV=docker-prod
#
#   # Deploy para staging
#   make deploy ENV=docker-staging
#
#   # Limpar arquivos temporários
#   make clean
#
#   # Pipeline completo
#   make generate && make validate && make deploy ENV=docker-prod
#
# VARIÁVEIS:
#   ENV         Ambiente alvo para deploy (docker-prod|docker-staging|docker-dev)
#   ENVS        Lista de ambientes disponíveis (padrão: docker-prod docker-staging docker-dev)
#   TEMPLATE    Caminho do template Jinja2 (padrão: dashboards/templates/vm-dashboard-geo.ndjson.j2)
#
# ESTRUTURA DE DIRETÓRIOS ESPERADA:
#   .
#   ├── Makefile
#   ├── scripts/
#   │   ├── generate_dashboard.py    # Script Python de geração
#   │   └── deploy_dashboard.sh      # Script Bash de deploy
#   ├── configs/
#   │   ├── nova-vm-prod.yaml        # Config produção
#   │   ├── nova-vm-staging.yaml     # Config staging
#   │   └── nova-vm-dev.yaml         # Config desenvolvimento
#   ├── dashboards/
#   │   ├── templates/
#   │   │   └── vm-dashboard-geo.ndjson.j2
#   │   ├── production/
#   │   ├── staging/
#   │   └── development/
#   └── README.md
#
# REQUISITOS:
#   Ferramentas:
#     - Python 3.8+           (geração de dashboards)
#     - jq                    (validação JSON/NDJSON)
#     - bash                  (deploy via API)
#     - curl                  (deploy via API)
#     - make                  (GNU Make 3.81+)
#
#   Pacotes Python:
#     - jinja2>=3.1.0
#     - pyyaml>=6.0
#
#   Variáveis de Ambiente (para deploy):
#     - KIBANA_URL            URL do Kibana
#     - KIBANA_USER           Usuário do Kibana
#     - KIBANA_PASS           Senha do Kibana
#
# FUNCIONAMENTO:
#   1. generate:
#      Para cada ambiente em ENVS:
#        - Lê template Jinja2
#        - Lê config YAML do ambiente
#        - Gera dashboard NDJSON
#        - Salva em dashboards/<ambiente>/
#
#   2. validate:
#      Para cada arquivo .ndjson gerado:
#        - Valida sintaxe com jq
#        - Aborta se encontrar erro
#
#   3. deploy:
#      - Requer variável ENV
#      - Localiza dashboard do ambiente
#      - Faz upload via API Kibana
#      - Usa credenciais de ambiente
#
#   4. clean:
#      - Remove arquivos .ndjson.bak
#      - Remove arquivos temporários
#
# CÓDIGOS DE RETORNO:
#   0    Sucesso
#   1    Erro na execução
#
# NOTAS:
#   - Todos os targets usam @ para saída limpa
#   - .PHONY evita conflitos com arquivos de mesmo nome
#   - Validação para no primeiro erro encontrado
#   - Deploy requer especificação explícita do ambiente
#
# SEGURANÇA:
#   - Credenciais via variáveis de ambiente
#   - Não expõe senhas em logs
#   - Validação antes de deploy
#
# AUTOR:
#   Erivando Sena
#
# VERSÃO:
#   1.0.0
#
# DATA:
#   2025-10-25
#
################################################################################

# Declaração de targets que não são arquivos
.PHONY: help generate validate deploy clean

# Variáveis de configuração
ENVS := docker-prod docker-staging docker-dev
TEMPLATE := dashboards/templates/vm-dashboard-geo.ndjson.j2

################################################################################
# TARGET: help
# Descrição: Exibe mensagem de ajuda com comandos disponíveis
################################################################################
help:
	@echo "🔧 Comandos disponíveis:"
	@echo ""
	@echo "  make generate              - Gera dashboards para todos os ambientes"
	@echo "  make validate              - Valida arquivos NDJSON"
	@echo "  make deploy ENV=<ambiente> - Deploy dashboard para ambiente específico"
	@echo "  make clean                 - Remove arquivos gerados"
	@echo ""
	@echo "Ambientes disponíveis:"
	@echo "  $(ENVS)"
	@echo ""
	@echo "Exemplos:"
	@echo "  make generate"
	@echo "  make validate"
	@echo "  make deploy ENV=docker-prod"
	@echo "  make clean"
	@echo ""

################################################################################
# TARGET: generate
# Descrição: Gera dashboards para todos os ambientes usando templates Jinja2
# Dependências: Python 3.8+, jinja2, pyyaml
################################################################################
generate:
	@echo "📊 Gerando dashboards..."
	@for env in $(ENVS); do \
		echo "  → Processando ambiente: $$env"; \
		python3 scripts/generate_dashboard.py \
			$(TEMPLATE) \
			configs/$${env}.yaml \
			dashboards/$${env%-*}/vm-dashboard-$${env}-geo.ndjson; \
	done
	@echo "✓ Geração concluída!"

################################################################################
# TARGET: validate
# Descrição: Valida sintaxe NDJSON de todos os dashboards gerados
# Dependências: jq
################################################################################
validate:
	@echo "Validando dashboards..."
	@for file in dashboards/*/*.ndjson; do \
		echo "  → Validando: $$file"; \
		jq empty $$file || exit 1; \
	done
	@echo "✓ Todos os arquivos válidos"

################################################################################
# TARGET: deploy
# Descrição: Faz deploy de dashboard para ambiente específico
# Parâmetros: ENV (obrigatório) - Nome do ambiente
# Dependências: bash, curl, KIBANA_URL, KIBANA_USER, KIBANA_PASS
# Exemplo: make deploy ENV=docker-prod
################################################################################
deploy:
	@if [ -z "$(ENV)" ]; then \
		echo "✗ Erro: Especifique o ambiente com ENV=docker-prod"; \
		exit 1; \
	fi
	@echo "Fazendo deploy: $(ENV)"
	@bash scripts/deploy_dashboard.sh dashboards/production/vm-dashboard-$(ENV)-geo.ndjson
	@echo "✓ Deploy concluído!"

################################################################################
# TARGET: clean
# Descrição: Remove arquivos temporários e backups
################################################################################
clean:
	@echo "Limpando arquivos gerados..."
	@find dashboards -name "*.ndjson.bak" -delete 2>/dev/null || true
	@echo "✓ Limpeza concluída"