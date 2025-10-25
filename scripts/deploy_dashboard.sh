#!/bin/bash
# scripts/deploy_dashboard.sh

set -e

# Configurações
KIBANA_URL="${KIBANA_URL:-http://localhost:5601}"
KIBANA_USER="${KIBANA_USER:-elastic}"
KIBANA_PASS="${KIBANA_PASS}"
DASHBOARD_FILE="$1"

# Validações
if [ -z "$DASHBOARD_FILE" ]; then
    echo "Erro: Arquivo de dashboard não especificado"
    echo "Uso: ./deploy_dashboard.sh <arquivo.ndjson>"
    exit 1
fi

if [ ! -f "$DASHBOARD_FILE" ]; then
    echo "Erro: Arquivo não encontrado: $DASHBOARD_FILE"
    exit 1
fi

# Validar NDJSON
echo "🔍 Validando arquivo NDJSON..."
if ! jq -e . "$DASHBOARD_FILE" > /dev/null 2>&1; then
    echo "Erro: Arquivo NDJSON inválido"
    exit 1
fi

echo "Arquivo NDJSON válido"

# Deploy via API
echo "Fazendo deploy para Kibana: $KIBANA_URL"

RESPONSE=$(curl -s -w "\n%{http_code}" \
    -X POST "${KIBANA_URL}/api/saved_objects/_import" \
    -H "kbn-xsrf: true" \
    -u "${KIBANA_USER}:${KIBANA_PASS}" \
    --form file=@"${DASHBOARD_FILE}" \
    --form overwrite=true)

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)

if [ "$HTTP_CODE" == "200" ]; then
    echo "Deploy realizado com sucesso!"
    echo "$BODY" | jq .
else
    echo "Erro no deploy (HTTP $HTTP_CODE)"
    echo "$BODY"
    exit 1
fi
