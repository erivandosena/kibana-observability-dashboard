<div align="center">

# Kibana Observability Automation 🚀

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/downloads/)
[![Jinja2](https://img.shields.io/badge/jinja2-3.1%2B-green)](https://jinja.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![GitHub CI](https://img.shields.io/badge/CI-GitHub%20Actions-blue)](https://github.com/features/actions)
[![GitLab CI](https://img.shields.io/badge/CI-GitLab%20CI-orange)](https://docs.gitlab.com/ee/ci/)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](https://github.com/erivandosena/kibana-observability-dashboard/graphs/commit-activity)

<img src="https://www.vectorlogo.zone/logos/elastic/elastic-ar21.svg" alt="Elastic Stack" width="200"/>

> 🚀 Geração automatizada de dashboards Kibana usando templates Jinja2 e CI/CD

[Documentação](#instalação) • [Quickstart](#uso) • [Issues](https://github.com/erivandosena/kibana-observability-dashboard/issues) • [Contributing](#contribuindo)

</div>

---

## 📑 Índice

- [Sobre](#-sobre)
- [Features](#-features)
- [Pré-requisitos](#-pré-requisitos)
- [Instalação](#-instalação)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Configuração](#️-configuração)
- [Uso](#-uso)
- [CI/CD](#-cicd)
  - [GitHub Actions](#github-actions)
  - [GitLab CI/CD](#gitlab-cicd)
- [Troubleshooting](#-troubleshooting)
- [Contribuindo](#-contribuindo)
- [Licença](#-licença)
- [Autores](#-autores)
- [Referências](#-referências)

---

## 📖 Sobre

**Kibana Observability Automation** é um sistema completo de automação para criação e deploy de dashboards Kibana em múltiplos ambientes.

### Por que usar este projeto?

- ⚡ **Rápido**: Crie dashboards para dezenas de VMs em minutos
- 🎯 **Consistente**: Mantenha padronização em toda infraestrutura
- 🔄 **Automatizado**: CI/CD integrado com GitHub Actions e GitLab CI/CD
- 📝 **Simples**: Configure apenas 6 variáveis em YAML
- 🔧 **Multi-plataforma**: Suporta GitHub e GitLab

### Tecnologias

- **Templates Jinja2** para parametrização de variáveis
- **Scripts Python 3.8+** para geração automática
- **GitHub Actions / GitLab CI** para CI/CD integrado
- **Makefile** para automação de tarefas
- **API Kibana** para deploy programático

---

## ✨ Features

- 🎨 **Templates Parametrizados**: 6 variáveis configuráveis (INDEX_PATTERN, HOSTNAME, IP_ADDRESS, PREFIX, PATTERN_ID, VM_TYPE)
- 🤖 **Pipeline Automatizado**: Generate → Validate → Deploy em um único comando
- 🔄 **CI/CD Multi-plataforma**: GitHub Actions e GitLab CI/CD (padrão + GitOps)
- 📊 **37 Visualizações Incluídas**: Dashboard completo com:
  - Gráficos de logs e eventos
  - Análise de erros e performance
  - Métricas de containers (Docker/Containerd)
  - Geolocalização de acessos (GeoIP)
  - Heatmaps de atividade
  - Tabelas detalhadas
- 🚀 **Escalável**: Crie dashboards para múltiplas VMs rapidamente
- 📝 **Documentado**: Guias detalhados e exemplos práticos
- 🔒 **Seguro**: Secrets management para credenciais
- ✓ **Validado**: Verificação automática de JSON e variáveis

---

## 📋 Pré-requisitos

### Obrigatório

- **Python 3.8+** ([Download](https://www.python.org/downloads/))
- **jq** (para validação JSON)
```


# Ubuntu/Debian

sudo apt-get install jq

# macOS

brew install jq

# Windows (Chocolatey)

choco install jq

```
- **Git**
- Acesso ao **Kibana 7.x ou superior**

### Opcional

- **Make** (para usar Makefile)
- **curl** (para deploy via API)

---

## 🚀 Instalação

### 1. Clone o repositório

```

git clone https://github.com/erivandosena/kibana-observability-dashboard.git
cd kibana-observability

```

### 2. Instale as dependências Python

```

pip install -r requirements.txt

```

**Dependências instaladas:**
- `jinja2>=3.1.0` - Template engine
- `pyyaml>=6.0` - Parser YAML

### 3. Verifique a instalação

```

make help

```

**Saída esperada:**
```

🔧 Comandos disponíveis:
make generate ENV=<env>  - Gera dashboard para ambiente
make validate ENV=<env>  - Valida dashboard gerado
make deploy ENV=<env>    - Deploy dashboard no Kibana
make all ENV=<env>       - Pipeline completo
make clean               - Remove arquivos temporários

```

---

## 📁 Estrutura do Projeto

```

kibana-observability/
├── .github/
│   └── workflows/
│       └── deploy-dashboards.yml       \# CI/CD GitHub Actions
├── .gitlab-ci.yml                      \# CI/CD GitLab (Padrão)
├── .gitlab-ci-gitops.yml               \# CI/CD GitLab (GitOps)
├── .gitignore                          \# Arquivos ignorados
├── Makefile                            \# Comandos automatizados
├── README.md                           \# Este arquivo
├── requirements.txt                    \# Dependências Python
├── configs/
│   └── nova-vm.yaml                    \# Exemplo de configuração
├── dashboards/
│   ├── development/                    \# Dashboards de dev (não versionados)
│   ├── production/                     \# Dashboards de prod (não versionados)
│   ├── staging/                        \# Dashboards de staging (não versionados)
│   └── templates/
│       └── vm-dashboard-geo.ndjson.j2  \# Template Jinja2 (versionado)
├── scripts/
│   ├── deploy_dashboard.sh             \# Script de deploy via API
│   └── generate_dashboard.py           \# Script de geração (Jinja2)
└── visualizations/
├── docker-prod/                        \# Visualizações customizadas
└── shared/                             \# Visualizações compartilhadas

```

---

## ⚙️ Configuração

### 1. Crie um arquivo de configuração

```

cp configs/nova-vm.yaml configs/minha-vm.yaml
vim configs/minha-vm.yaml

```

### 2. Configure as variáveis obrigatórias

```


# configs/minha-vm.yaml

INDEX_PATTERN: minha_vm-logs-*
PATTERN_ID: minha_vm_logs_pattern
PREFIX: '[minha-vm]'
IP_ADDRESS: 10.160.21.100
HOSTNAME: minha-vm
VM_TYPE: vm_minha-vm

metadata:
environment: production
description: Dashboard de logs para minha VM
owner: devops-team
version: 1.0.0
created_at: 2025-10-24

```

### 3. Tabela de Variáveis

| Variável | Descrição | Exemplo | Obrigatório |
|----------|-----------|---------|-------------|
| `INDEX_PATTERN` | Padrão de índice Elasticsearch | `minha_vm-logs-*` | ✓ Sim |
| `PATTERN_ID` | ID único do index pattern | `minha_vm_logs_pattern` | ✓ Sim |
| `PREFIX` | Prefixo visual nos títulos | `[minha-vm]` | ✓ Sim |
| `IP_ADDRESS` | IP da VM | `10.160.21.100` | ✓ Sim |
| `HOSTNAME` | Nome do host | `minha-vm` | ✓ Sim |
| `VM_TYPE` | Tipo/categoria da VM | `vm_minha-vm` | ✓ Sim |
| **`KIBANA_URL`** | **URL do Kibana** | `https://kibana.domain.com` | **✓ Sim** |

**⚠ IMPORTANTE**: Todas as variáveis devem estar em **MAIÚSCULAS**

---

## 🎯 Uso

### Quickstart (Recomendado)

```


# Pipeline completo em um comando

make all ENV=minha-vm

```

Isso irá:
1. ✓ Gerar o dashboard
2. ✓ Validar o JSON
3. ✓ Fazer deploy no Kibana

### Comandos Individuais

#### Opção 1: Usando Makefile

```


# 1. Gerar dashboard

make generate ENV=minha-vm

# 2. Validar dashboard gerado

make validate ENV=minha-vm

# 3. Deploy no Kibana

make deploy ENV=minha-vm

```

#### Opção 2: Usando Python diretamente

```

python3 scripts/generate_dashboard.py \
dashboards/templates/vm-dashboard-geo.ndjson.j2 \
configs/minha-vm.yaml \
dashboards/production/vm-dashboard-minha-vm-geo.ndjson

```

### Validação Manual

```

jq empty dashboards/production/vm-dashboard-minha-vm-geo.ndjson
echo "✓ JSON válido"

```

### Importar no Kibana

#### Opção A: Interface Web

1. Acesse Kibana → **Stack Management** → **Saved Objects**
2. Clique em **Import**
3. Selecione o arquivo `.ndjson` gerado
4. Marque "**Automatically overwrite conflicts**"
5. Clique em **Import**

**✓ Resultado esperado**: 40 objetos importados (1 index-pattern + 37 visualizações + 1 dashboard)

#### Opção B: API (Automação)

```

export KIBANA_URL="http://localhost:5601"
export KIBANA_USER="elastic"
export KIBANA_PASS="sua-senha"

bash scripts/deploy_dashboard.sh \
dashboards/production/vm-dashboard-minha-vm-geo.ndjson

```

---

## 🔄 CI/CD

O projeto suporta **dois sistemas de CI/CD**: GitHub Actions e GitLab CI/CD.

### GitHub Actions

#### Workflow

O projeto inclui pipeline CI/CD completo para GitHub:

```

on:
push:
branches: [main]
pull_request:
branches: [main]

jobs:
validate:
\# Valida sintaxe YAML, templates Jinja2 e gera dashboards de teste

deploy-production:
\# Deploy automático em produção após aprovação

```

#### Configurar Secrets no GitHub

1. Acesse: **Settings** → **Secrets and variables** → **Actions**
2. Adicione os secrets:

| Secret | Descrição | Exemplo |
|--------|-----------|---------|
| `KIBANA_URL` | URL do Kibana | `https://kibana.domain.com` |
| `KIBANA_USER` | Usuário com permissão de escrita | `elastic` |
| `KIBANA_PASS` | Senha do usuário | `********` |

#### Trigger Manual

```


# Via GitHub UI: Actions → Deploy Dashboards → Run workflow

# Ou via gh CLI:

gh workflow run deploy-dashboards.yml

```

---

### GitLab CI/CD

O projeto oferece **duas versões** de pipeline GitLab CI/CD:

#### 1. `.gitlab-ci.yml` (Padrão GitLab CE)

Pipeline tradicional com stages: validate → test → deploy

**Características:**
- ✓ Validação de YAML e templates
- ✓ Testes de geração de dashboards
- ✓ Deploy manual para staging e production
- ✓ Deploy automático para development

#### 2. `.gitlab-ci-gitops.yml` (Padrão GitOps)

Pipeline avançado seguindo princípios GitOps

**Características:**
- ✓ Build de artefatos versionados
- ✓ Manifesto de deploy automático
- ✓ Verificação pós-deploy
- ✓ Cleanup de ambientes
- ✓ Retenção de artefatos (30 dias)

#### Configurar Variáveis no GitLab

Acesse: **Settings** → **CI/CD** → **Variables** e adicione:

##### Development
| Variável | Valor | Tipo | Protegida | Masked |
|----------|-------|------|-----------|--------|
| `KIBANA_DEV_URL` | `https://kibana-dev.empresa.com` | Variable | ✗ | ✗ |
| `KIBANA_DEV_USER` | `elastic` | Variable | ✗ | ✗ |
| `KIBANA_DEV_PASS` | `********` | Variable | ✓ | ✓ |

##### Staging
| Variável | Valor | Tipo | Protegida | Masked |
|----------|-------|------|-----------|--------|
| `KIBANA_STAGING_URL` | `https://kibana-staging.empresa.com` | Variable | ✓ | ✗ |
| `KIBANA_STAGING_USER` | `elastic` | Variable | ✓ | ✗ |
| `KIBANA_STAGING_PASS` | `********` | Variable | ✓ | ✓ |

##### Production
| Variável | Valor | Tipo | Protegida | Masked |
|----------|-------|------|-----------|--------|
| `KIBANA_PROD_URL` | `https://kibana.domain.com` | Variable | ✓ | ✗ |
| `KIBANA_PROD_USER` | `elastic` | Variable | ✓ | ✗ |
| `KIBANA_PROD_PASS` | `********` | Variable | ✓ | ✓ |

#### Como Usar no GitLab

**Opção 1: Usar pipeline padrão**
```


# O arquivo .gitlab-ci.yml já está configurado

git add .gitlab-ci.yml
git commit -m "ci: adiciona GitLab CI/CD"
git push origin main

```

**Opção 2: Usar pipeline GitOps**
```


# Renomear para usar o GitOps

mv .gitlab-ci.yml .gitlab-ci-standard.yml
mv .gitlab-ci-gitops.yml .gitlab-ci.yml

git add .gitlab-ci.yml
git commit -m "ci: migra para pipeline GitOps"
git push origin main

```

#### Branches e Deploy

| Branch | Ambiente | Trigger | Deploy |
|--------|----------|---------|--------|
| `develop` | Development | Automático | Automático |
| `staging` | Staging | Manual | Manual |
| `main` | Production | Manual | Manual |

#### Pipeline GitLab Stages

**Padrão:**
1. **validate** - Valida YAML, JSON e templates
2. **test** - Gera e testa dashboards
3. **deploy** - Deploy nos ambientes

**GitOps:**
1. **validate** - Validações de estrutura e configs
2. **build** - Gera artefatos e manifestos
3. **test** - Testes de integração
4. **deploy** - Apply em ambientes
5. **verify** - Verificação pós-deploy

---

## 🔧 Troubleshooting

### ✗ Erro: "Variável não substituída"

**Sintoma**: Variável `{{ VARIAVEL }}` permanece no dashboard

**Causa**: Variável não existe no config YAML ou está em minúsculas

**Solução**:
```


# Verifique o config

grep -i "HOSTNAME" configs/minha-vm.yaml

# Corrija: use MAIÚSCULAS

# ✗ Errado: hostname: minha-vm

# ✓ Certo:  HOSTNAME: minha-vm

```

### ✗ Erro: "FileNotFoundError"

**Sintoma**: Arquivo de template ou config não encontrado

**Solução**:
```


# Verifique se está no diretório raiz

pwd  \# Deve estar em /path/to/kibana-observability

# Liste os arquivos

ls -l dashboards/templates/vm-dashboard-geo.ndjson.j2
ls -l configs/minha-vm.yaml

```

### ✗ Erro: "Invalid JSON"

**Sintoma**: Dashboard gerado tem JSON inválido

**Solução**:
```


# Valide o JSON

jq empty dashboards/production/vm-dashboard-minha-vm-geo.ndjson

# Se houver erro, verifique template original

jq empty dashboards/templates/vm-dashboard-geo.ndjson.j2

```

### ⚠ Dashboard sem dados

**Sintoma**: Dashboard importado mas visualizações vazias

**Causa**: Index pattern não corresponde aos dados no Elasticsearch

**Solução**:
```


# Verifique índices no Elasticsearch

curl -X GET "http://localhost:9200/_cat/indices?v"

# Teste query no Kibana Dev Tools

GET minha_vm-logs-*/_search
{
"size": 1
}

```

### 🔍 Pipeline GitLab falha

**Sintoma**: Job falha com erro de permissão ou conexão

**Solução**:
```


# Verifique variáveis de ambiente

# GitLab UI: Settings → CI/CD → Variables

# Teste conexão local

curl -u "$KIBANA_USER:$KIBANA_PASS" "\$KIBANA_URL/api/status"

# Verifique se variáveis estão masked e protected corretamente

```

### 📚 Mais Problemas?

Consulte as [Issues](https://github.com/erivandosena/kibana-observability-dashboard/issues) ou abra uma nova.

---

## 🤝 Contribuindo

Contribuições são **muito bem-vindas**!

### Como Contribuir

1. **Fork** o projeto
2. Crie uma **branch** para sua feature (`git checkout -b feature/MinhaFeature`)
3. **Commit** suas mudanças (`git commit -m 'Add: nova funcionalidade'`)
4. **Push** para a branch (`git push origin feature/MinhaFeature`)
5. Abra um **Pull Request** (GitHub) ou **Merge Request** (GitLab)

### Padrão de Commits

Use [Conventional Commits](https://www.conventionalcommits.org/):

- `Add:` nova funcionalidade
- `Fix:` correção de bug
- `Docs:` documentação
- `Refactor:` refatoração de código
- `Test:` adição de testes
- `CI:` mudanças em CI/CD
- `Chore:` tarefas de manutenção

### Guidelines

- ✓ Siga PEP 8 para código Python
- ✓ Adicione testes quando aplicável
- ✓ Atualize a documentação
- ✓ Mantenha commits atômicos
- ✓ Use nomes descritivos para branches
- ✓ Teste em ambos CI/CD (GitHub e GitLab) quando possível

---

## 📄 Licença

Este projeto está sob a licença **MIT**. Veja [LICENSE](LICENSE) para detalhes.

```

MIT License

Copyright (c) 2025 Erivando Sena

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files...

```

---

## 👥 Autores

- **Erivando Sena** - *Desenvolvimento Inicial*

Veja também a lista de [contribuidores](https://github.com/erivandosena/kibana-observability-dashboard/contributors) que participaram deste projeto.

---

## 🙏 Agradecimentos

- **Elastic Stack Team** pela documentação excelente
- **Comunidade Kibana** pelos exemplos e boas práticas
- **GitHub** e **GitLab** pelas plataformas de CI/CD
- **Shields.io** pelos badges
- **Jinja2 Team** pelo template engine poderoso
- Todos os [contribuidores](https://github.com/erivandosena/kibana-observability-dashboard/contributors) 🎉

---

## 📚 Referências

1. [Elastic Kibana Documentation](https://www.elastic.co/guide/en/kibana/current/index.html)
2. [Jinja2 Template Designer Documentation](https://jinja.palletsprojects.com/templates/)
3. [GitHub Actions Documentation](https://docs.github.com/en/actions)
4. [GitLab CI/CD Documentation](https://docs.gitlab.com/ee/ci/)
5. [Kibana Saved Objects API](https://www.elastic.co/guide/en/kibana/current/saved-objects-api.html)
6. [ELK Stack Best Practices](https://www.elastic.co/docs/extend/kibana/development-best-practices)
7. [Python Best Practices](https://docs.python-guide.org/)
8. [GitOps Principles](https://www.gitops.tech/)

---

<div align="center">

*⭐ Se este projeto foi útil, considere dar uma estrela!*

[![GitHub stars](https://img.shields.io/github/stars/erivandosena/kibana-observability-dashboard?style=social)](https://github.com/erivandosena/kibana-observability-dashboard/stargazers)
[![GitLab stars](https://img.shields.io/badge/GitLab-stars-orange?logo=gitlab)](https://gitlab.com/erivandosena/kibana-observability-dashboard)

Made with ❤️ IaC

[⬆ Voltar ao topo](#kibana-observability-automation-)

</div>