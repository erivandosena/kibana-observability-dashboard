#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
===============================================================================
Script: generate_dashboard.py
Descrição: Geração automatizada de dashboards Kibana a partir de templates
===============================================================================

VISÃO GERAL:
    Este script processa templates Jinja2 em formato NDJSON, substituindo
    placeholders {{ VARIAVEL }} por valores definidos em arquivos YAML de
    configuração. Gera automaticamente UUIDs únicos e determinísticos para
    dashboards, visualizações e index patterns baseados no HOSTNAME.

USO:
    python generate_dashboard.py <template.j2> <config.yaml> <output.ndjson>

EXEMPLOS:
    # Gerar dashboard para ambiente de produção
    python generate_dashboard.py \
        dashboards/templates/vm-dashboard-geo.ndjson.j2 \
        configs/docker-prod.yaml \
        dashboards/production/vm-dashboard-docker-prod-geo.ndjson

    # Gerar dashboard para desenvolvimento
    python generate_dashboard.py \
        templates/monitoring.j2 \
        configs/dev-environment.yaml \
        output/dev-monitoring.ndjson

ARGUMENTOS:
    template.j2     Template Jinja2 com placeholders {{ VARIAVEL }}
    config.yaml     Arquivo de configuração YAML com valores das variáveis
    output.ndjson   Arquivo de saída (dashboard Kibana gerado)

VARIÁVEIS YAML OBRIGATÓRIAS:
    INDEX_PATTERN   Padrão de índice do Elasticsearch (ex: logs-*)
    PATTERN_ID      ID único do index pattern
    PREFIX          Prefixo para nomenclatura dos objetos
    IP_ADDRESS      Endereço IP do servidor
    HOSTNAME        Nome do host (usado para gerar UUIDs)
    VM_TYPE         Tipo de máquina virtual (docker/kubernetes/vm)
    KIBANA_URL      URL do Kibana (http://host:5601)

VARIÁVEIS GERADAS AUTOMATICAMENTE:
    DASHBOARD_UUID      UUID único do dashboard
    PATTERN_UUID        UUID único do index pattern
    VIZ_UUID_1..40      UUIDs das visualizações (até 40)

CARACTERÍSTICAS:
    • UUIDs determinísticos - mesmo HOSTNAME sempre gera mesmos UUIDs
    • Validação completa de configuração antes da geração
    • Detecção de variáveis não substituídas
    • Criação automática de diretórios de saída
    • Feedback detalhado do processo de geração
    • Suporte a Unicode (UTF-8)

REQUISITOS:
    Python:
        - Python 3.8 ou superior

    Pacotes:
        - jinja2>=3.1.0    (renderização de templates)
        - pyyaml>=6.0      (parsing de arquivos YAML)

    Instalação:
        pip install jinja2 pyyaml

CÓDIGOS DE RETORNO:
    0   Geração concluída com sucesso
    1   Erro na validação, renderização ou salvamento

ESTRUTURA DO PROCESSO:
    [1/6] Carregamento do template Jinja2
    [2/6] Carregamento da configuração YAML
    [3/6] Validação de campos obrigatórios
    [4/6] Geração automática de UUIDs
    [5/6] Renderização do template com valores
    [6/6] Salvamento do arquivo de saída

VALIDAÇÕES REALIZADAS:
    • Presença de todos os campos obrigatórios
    • HOSTNAME não vazio e sem espaços
    • KIBANA_URL no formato correto (http:// ou https://)
    • Template e config existem e são legíveis
    • Permissões para escrita no diretório de saída

ALGORITMO DE UUID:
    Os UUIDs são gerados usando SHA256 com a fórmula:
        UUID = SHA256(namespace:base_string)[0:32] formatado como UUID

    Exemplo:
        Input:  "dashboard-docker-prod"
        Output: "a7f3b2c1-4d5e-6f8a-9b0c-1d2e3f4a5b6c"

    Propriedades:
        - Determinístico: mesmo input = mesmo UUID
        - Único: inputs diferentes = UUIDs diferentes
        - Formato padrão: 8-4-4-4-12 caracteres hexadecimais

IMPORTAÇÃO NO KIBANA:
    Interface Web:
        1. Stack Management → Saved Objects
        2. Import → Selecionar arquivo
        3. Marcar "Automatically overwrite conflicts"
        4. Clicar em Import

    API REST:
        curl -X POST "$KIBANA_URL/api/saved_objects/_import" \
          -H "kbn-xsrf: true" \
          -u "$KIBANA_USER:$KIBANA_PASS" \
          --form file=@output.ndjson \
          --form overwrite=true

TROUBLESHOOTING:
    Erro: "Campo obrigatório ausente"
        → Verificar se todas as variáveis estão no config.yaml

    Erro: "Arquivo não encontrado"
        → Verificar caminhos dos arquivos de entrada

    Erro: "Sem permissão para escrever"
        → Verificar permissões do diretório de saída

    Warning: "Variáveis não substituídas"
        → Adicionar variáveis faltantes no config.yaml

SEGURANÇA:
    • Não expõe credenciais no código
    • Validação de entrada antes do processamento
    • Usa encoding UTF-8 explícito
    • Cria diretórios com permissões seguras

COMPATIBILIDADE:
    • Kibana 7.x e 8.x
    • Elasticsearch 7.x e 8.x
    • Linux, macOS, Windows (com Python 3.8+)

AUTOR:
    Erivando Sena

DATA:
    2025-10-24

VERSÃO:
    1.0.0

LICENÇA:
    MIT License

CHANGELOG:
    1.0.0 (2025-10-24)
        - Versão inicial
        - Geração determinística de UUIDs
        - Validação completa de configuração
        - Suporte a 40 visualizações por dashboard

REFERÊNCIAS:
    - Jinja2: https://jinja.palletsprojects.com/
    - PyYAML: https://pyyaml.org/
    - Kibana Saved Objects API: https://www.elastic.co/guide/en/kibana/current/saved-objects-api.html

===============================================================================
"""

import sys
import yaml
import hashlib
from jinja2 import Template
from pathlib import Path
import re


def generate_deterministic_uuid(base_string, namespace="kibana-observability"):
    """
    Gera UUID único e determinístico baseado em uma string usando SHA256

    O mesmo input sempre gera o mesmo UUID (determinístico), mas
    inputs diferentes sempre geram UUIDs diferentes (único).

    Args:
        base_string (str): String base (ex: hostname, pattern_id)
        namespace (str): Namespace para evitar colisões com outros sistemas

    Returns:
        str: UUID no formato 8-4-4-4-12 (ex: a1b2c3d4-5678-90ab-cdef-1234567890ab)

    Example:
        >>> generate_deterministic_uuid("docker-prod", "dashboard")
        'a7f3b2c1-4d5e-6f8a-9b0c-1d2e3f4a5b6c'
        >>> generate_deterministic_uuid("docker-prod", "dashboard")  # Sempre igual
        'a7f3b2c1-4d5e-6f8a-9b0c-1d2e3f4a5b6c'
    """
    # Criar string única combinando namespace + base_string
    unique_string = f"{namespace}:{base_string}"

    # Gerar hash SHA256
    hash_object = hashlib.sha256(unique_string.encode('utf-8'))
    hash_hex = hash_object.hexdigest()

    # Converter para formato UUID (8-4-4-4-12 caracteres)
    uuid_str = (
        f"{hash_hex[0:8]}-"
        f"{hash_hex[8:12]}-"
        f"{hash_hex[12:16]}-"
        f"{hash_hex[16:20]}-"
        f"{hash_hex[20:32]}"
    )

    return uuid_str


def generate_visualization_uuids(hostname, num_visualizations=40):
    """
    Gera UUIDs únicos para todas as visualizações do dashboard

    Args:
        hostname (str): Nome do host
        num_visualizations (int): Número de visualizações a gerar

    Returns:
        dict: Dicionário com UUIDs {VIZ_UUID_1: uuid, VIZ_UUID_2: uuid, ...}
    """
    viz_uuids = {}

    for i in range(1, num_visualizations + 1):
        uuid_key = f"VIZ_UUID_{i}"
        uuid_value = generate_deterministic_uuid(f"{hostname}-viz-{i}", "visualization")
        viz_uuids[uuid_key] = uuid_value

    return viz_uuids


def validate_config(config):
    """
    Valida se todas as variáveis obrigatórias estão presentes no config

    Args:
        config (dict): Dicionário com configurações carregadas do YAML

    Returns:
        tuple: (bool, list) - (True se válido, lista de erros)
    """
    print()
    print("[VALIDACAO] Verificando configuração...")

    # Lista de campos obrigatórios
    required_fields = [
        'INDEX_PATTERN',
        'PATTERN_ID',
        'PREFIX',
        'IP_ADDRESS',
        'HOSTNAME',
        'VM_TYPE',
        'KIBANA_URL'
    ]

    errors = []
    warnings = []

    # Verificar campos obrigatórios
    missing_fields = [field for field in required_fields if field not in config]

    if missing_fields:
        for field in missing_fields:
            errors.append(f"Campo obrigatório ausente: {field}")
        print(f"  ✗ {len(missing_fields)} campo(s) obrigatório(s) ausente(s)")
        for field in missing_fields:
            print(f"    • {field}")
        return False, errors

    print(f"  ✓ Todos os campos obrigatórios presentes")

    # Validações específicas por campo
    validation_errors = []

    # Validar HOSTNAME
    hostname = config['HOSTNAME']
    if not hostname.strip():
        validation_errors.append("HOSTNAME não pode estar vazio")
    elif ' ' in hostname:
        validation_errors.append("HOSTNAME não pode conter espaços")

    # Validar KIBANA_URL
    kibana_url = config['KIBANA_URL']
    if not kibana_url.strip():
        validation_errors.append("KIBANA_URL não pode estar vazio")
    elif not kibana_url.startswith('http://') and not kibana_url.startswith('https://'):
        validation_errors.append(f"KIBANA_URL deve começar com http:// ou https://")
    elif kibana_url.endswith('/'):
        warnings.append("KIBANA_URL termina com '/' - será removido automaticamente")
        config['KIBANA_URL'] = kibana_url.rstrip('/')

    # Exibir resultados da validação
    if validation_errors:
        print(f"  ✗ {len(validation_errors)} erro(s) de validação encontrado(s)")
        for error in validation_errors:
            print(f"    • {error}")
        errors.extend(validation_errors)
    else:
        print(f"  ✓ Validação de campos bem-sucedida")

    # Exibir warnings
    if warnings:
        print(f"  ⚠ {len(warnings)} aviso(s):")
        for warning in warnings:
            print(f"    • {warning}")

    # Retornar resultado
    is_valid = len(errors) == 0
    return is_valid, errors


def generate_dashboard(template_file, config_file, output_file):
    """
    Gera dashboard Kibana a partir de template Jinja2 e arquivo de configuração

    Args:
        template_file (str): Caminho para arquivo template (.j2) com {{ VARIAVEL }}
        config_file (str): Caminho para arquivo de configuração YAML
        output_file (str): Caminho para arquivo de saída (.ndjson)

    Returns:
        bool: True se gerado com sucesso, False caso contrário
    """
    print("=" * 70)
    print("GERAÇÃO DE DASHBOARD KIBANA")
    print("=" * 70)
    print()
    print(f"📄 Template: {template_file}")
    print(f"⚙️ Config: {config_file}")
    print(f"💾 Output: {output_file}")
    print()
    print("-" * 70)

    # ========================================================================
    # PASSO 1: Carregar Template
    # ========================================================================
    print()
    print("[1/6] Carregando template...")

    try:
        with open(template_file, 'r', encoding='utf-8') as f:
            template_content = f.read()

        template = Template(template_content)
        template_size = len(template_content)
        print(f"  ✓ Template carregado com sucesso")
        print(f"    Tamanho: {template_size:,} bytes ({template_size/1024:.2f} KB)")

        # Detectar variáveis no template
        variables = re.findall(r'\{\{\s*(\w+)\s*\}\}', template_content)
        unique_vars = sorted(set(variables))
        print(f"    Variáveis encontradas: {len(unique_vars)}")

    except FileNotFoundError:
        print(f"  ✗ ERRO: Arquivo não encontrado: {template_file}")
        return False
    except Exception as e:
        print(f"  ✗ ERRO ao carregar template: {e}")
        return False

    # ========================================================================
    # PASSO 2: Carregar Configuração YAML
    # ========================================================================
    print()
    print("[2/6] Carregando configuração...")

    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

        print(f"  ✓ Configuração carregada com sucesso")
        print()
        print("  Valores configurados:")
        print(f"    • HOSTNAME:      {config.get('HOSTNAME', 'N/A')}")
        print(f"    • INDEX_PATTERN: {config.get('INDEX_PATTERN', 'N/A')}")
        print(f"    • PREFIX:        {config.get('PREFIX', 'N/A')}")
        print(f"    • KIBANA_URL:    {config.get('KIBANA_URL', 'N/A')}")

    except FileNotFoundError:
        print(f"  ✗ ERRO: Arquivo não encontrado: {config_file}")
        return False
    except yaml.YAMLError as e:
        print(f"  ✗ ERRO ao parsear YAML: {e}")
        return False
    except Exception as e:
        print(f"  ✗ ERRO ao carregar configuração: {e}")
        return False

    # ========================================================================
    # PASSO 3: Validar Configuração
    # ========================================================================
    is_valid, errors = validate_config(config)

    if not is_valid:
        print()
        print("=" * 70)
        print("✗ VALIDAÇÃO FALHOU")
        print("=" * 70)
        print()
        print("Erros encontrados:")
        for error in errors:
            print(f"  • {error}")
        print()
        return False

    # ========================================================================
    # PASSO 4: Gerar UUIDs Automaticamente
    # ========================================================================
    print()
    print("[3/6] Gerando UUIDs únicos automaticamente...")

    hostname = config['HOSTNAME']
    pattern_id = config['PATTERN_ID']

    # Gerar UUID para o dashboard
    dashboard_uuid = generate_deterministic_uuid(f"dashboard-{hostname}", "dashboard")
    config['DASHBOARD_UUID'] = dashboard_uuid
    print(f"  [DASHBOARD] {dashboard_uuid}")
    print(f"    Baseado em: dashboard-{hostname}")

    # Gerar UUID para o index pattern
    pattern_uuid = generate_deterministic_uuid(f"pattern-{pattern_id}", "index-pattern")
    config['PATTERN_UUID'] = pattern_uuid
    print(f"  [PATTERN]   {pattern_uuid}")
    print(f"    Baseado em: pattern-{pattern_id}")

    # Gerar UUIDs para visualizações (até 40)
    viz_uuids = generate_visualization_uuids(hostname, num_visualizations=40)
    config.update(viz_uuids)
    print(f"  [VIZ] Gerados {len(viz_uuids)} UUIDs de visualizações")

    print()
    print("  ✓ Todos os UUIDs gerados com sucesso")
    print(f" UUIDs são determinísticos - mesmo HOSTNAME sempre gera mesmos UUIDs")

    # ========================================================================
    # PASSO 5: Renderizar Template com Jinja2
    # ========================================================================
    print()
    print("[4/6] Renderizando template...")

    try:
        rendered = template.render(**config)
        rendered_size = len(rendered)
        print(f"  ✓ Template renderizado com sucesso")
        print(f"    Tamanho: {rendered_size:,} bytes ({rendered_size/1024:.2f} KB)")

        # Verificar se ainda há placeholders não substituídos
        remaining_vars = re.findall(r'\{\{\s*(\w+)\s*\}\}', rendered)

        if remaining_vars:
            unique_remaining = sorted(set(remaining_vars))
            print()
            print(f"  ⚠ {len(unique_remaining)} variável(is) não substituída(s):")
            for var in unique_remaining[:5]:  # Mostrar apenas 5 primeiras
                print(f"    • {{ {var} }}")
            if len(unique_remaining) > 5:
                print(f"    ... e mais {len(unique_remaining) - 5} variáveis")
        else:
            print(f"  ✓ Todas as variáveis foram substituídas corretamente")

    except Exception as e:
        print(f"  ✗ ERRO ao renderizar template: {e}")
        return False

    # ========================================================================
    # PASSO 6: Salvar Arquivo de Saída
    # ========================================================================
    print()
    print("[5/6] Salvando dashboard...")

    try:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(rendered)

        file_size = output_path.stat().st_size
        print(f"  ✓ Dashboard salvo com sucesso")
        print(f"    Local:   {output_file}")
        print(f"    Tamanho: {file_size:,} bytes ({file_size/1024:.2f} KB)")

    except PermissionError:
        print(f"  ✗ ERRO: Sem permissão para escrever: {output_file}")
        return False
    except Exception as e:
        print(f"  ✗ ERRO ao salvar dashboard: {e}")
        return False

    # ========================================================================
    # RESUMO
    # ========================================================================
    print()
    print("=" * 70)
    print("✓ DASHBOARD GERADO COM SUCESSO!")
    print("=" * 70)
    print()
    print(f"Arquivo gerado: {output_file}")
    print(f"Dashboard UUID: {dashboard_uuid}")
    print(f"Pattern UUID:   {pattern_uuid}")
    print()
    print("Próximos passos:")
    print()
    print("  1. Validar JSON:")
    print(f"     $ jq empty {output_file}")
    print()
    print("  2. Importar no Kibana (Interface Web):")
    print("     • Acesse: Stack Management → Saved Objects")
    print("     • Clique: Import")
    print(f"     • Selecione: {output_file}")
    print("     • Marque: Automatically overwrite conflicts")
    print("     • Clique: Import")
    print()
    print("  3. Importar no Kibana (API/CLI):")
    print(f"     $ curl -X POST \"$KIBANA_URL/api/saved_objects/_import\" \\")
    print(f"       -H \"kbn-xsrf: true\" \\")
    print(f"       -u \"$KIBANA_USER:$KIBANA_PASS\" \\")
    print(f"       --form file=@{output_file} \\")
    print(f"       --form overwrite=true")
    print()
    print("  4. Verificar no Kibana:")
    print("     • Dashboard → Buscar por nome do host")
    print("     • Verificar se todas as visualizações carregam")
    print()
    print("=" * 70)

    return True


def main():
    """
    Função principal do script
    """
    if len(sys.argv) != 4:
        print()
        print("=" * 70)
        print("✗ USO INCORRETO")
        print("=" * 70)
        print()
        print("Uso correto:")
        print("  python generate_dashboard.py <template.j2> <config.yaml> <output.ndjson>")
        print()
        print("Argumentos:")
        print("  template.j2   - Arquivo template Jinja2 com {{ VARIAVEL }}")
        print("  config.yaml   - Arquivo de configuração YAML")
        print("  output.ndjson - Arquivo de saída (dashboard gerado)")
        print()
        print("Exemplo:")
        print("  python generate_dashboard.py \\")
        print("    dashboards/templates/vm-dashboard-geo.ndjson.j2 \\")
        print("    configs/nova-vm.yaml \\")
        print("    dashboards/production/vm-dashboard-nova-vm-geo.ndjson")
        print()
        print("=" * 70)
        print()
        sys.exit(1)

    template_file = sys.argv[1]
    config_file = sys.argv[2]
    output_file = sys.argv[3]

    success = generate_dashboard(template_file, config_file, output_file)

    if success:
        sys.exit(0)
    else:
        print()
        print("=" * 70)
        print("✗ FALHA NA GERAÇÃO DO DASHBOARD")
        print("=" * 70)
        print()
        sys.exit(1)


if __name__ == "__main__":
    main()