# Estrutura do Repositório DARWIN

**Última atualização:** 22 de Outubro de 2025  
**Status:** Reorganização Completa ✅

## 📁 Estrutura de Diretórios

```
kec-biomaterials-scaffolds/
├── .github/                    # GitHub workflows e configurações
│   └── workflows/              # GitHub Actions CI/CD
│       └── ci.yml              # Workflow de CI
│
├── backups/                    # Backups do repositório
│   └── reorganization-2025-10-22/  # Backup pré-reorganização
│
├── benchmarks/                 # Benchmarks de performance
│
├── config/                     # Configurações globais
│
├── credentials/                # Credenciais (gitignored)
│
├── darwin/                     # Código principal do DARWIN
│   ├── archive/                # Arquivos históricos do darwin
│   ├── backend/                # Backend FastAPI
│   │   └── kec_unified_api/    # API unificada principal
│   ├── bin/                    # Binários e executáveis
│   ├── config/                 # Configurações do Darwin
│   ├── data/                   # Dados do Darwin
│   ├── docs/                   # Documentação específica do Darwin
│   ├── frontend/               # Frontend Next.js
│   │   └── ui/                 # Interface de usuário
│   ├── infra/                  # Infraestrutura do Darwin
│   ├── mcp/                    # MCP (Model Context Protocol) server
│   ├── notebooks/              # Jupyter notebooks do Darwin
│   ├── pipeline/               # Pipelines de processamento
│   ├── reports/                # Relatórios do Darwin
│   ├── results/                # Resultados de execução
│   ├── scripts/                # Scripts específicos do Darwin
│   ├── static/                 # Arquivos estáticos
│   ├── tests/                  # Testes do Darwin
│   └── tools/                  # Ferramentas do Darwin
│
├── darwin-browser-extension/   # Extensão de navegador
│
├── darwin-core/                # Core do Darwin (submodule futuro)
│
├── darwin-custom-gpt-schema.json  # Schema para Custom GPT
│
├── darwin-mcp-connector.py     # Conector MCP
│
├── darwin-openapi-schema.json  # Schema OpenAPI
│
├── darwin-plugin-biomaterials/ # Plugin Biomaterials (submodule futuro)
│
├── darwin-remote-mcp-server.py # MCP server remoto
│
├── darwin-remote-mcp-server-fixed.py  # MCP server corrigido
│
├── darwin-web-interface.html   # Interface web
│
├── data/                       # Dados globais (gitignored em parte)
│
├── docker/                     # Configurações Docker
│
├── docs/                       # **Documentação Principal**
│   ├── archive/                # Arquivos históricos
│   │   ├── sessions/           # Sessões de desenvolvimento
│   │   ├── checkpoints/        # Checkpoints de progresso
│   │   ├── reports/            # Relatórios finais
│   │   ├── status/             # Documentos de status
│   │   └── progress/           # Documentos de progresso (HELIOBIOLOGY_*, etc.)
│   ├── architecture/           # Documentação de arquitetura
│   ├── guides/                 # Guias de uso
│   │   └── integration/        # Guias de integração
│   ├── plugins/                # Documentação de plugins
│   ├── reference/              # Documentação de referência
│   └── security/               # Documentação de segurança
│
├── examples/                   # Exemplos de uso
│
├── infra/                      # **Infraestrutura Global**
│   ├── cloudflare/             # Configurações Cloudflare
│   ├── docker/                 # Docker configs
│   └── k8s/                    # Kubernetes manifests
│
├── k8s/                        # Kubernetes adicional
│
├── logs/                       # Logs (gitignored)
│
├── mcp-darwin-server/          # MCP Darwin server
│
├── monitoring/                 # Monitoramento
│
├── notebooks/                  # Jupyter notebooks globais
│
├── public/                     # Arquivos públicos (frontend)
│
├── reports/                    # Relatórios gerados
│
├── scripts/                    # **Scripts Organizados**
│   ├── automation/             # Scripts de automação
│   ├── deployment/             # Scripts de deploy (deploy*.sh, start*.sh)
│   ├── infrastructure/         # Scripts de infra (fix*.sh, install*.sh)
│   ├── mac/                    # Scripts específicos para macOS
│   ├── testing/                # Scripts de teste (test*.sh, smoke*.sh)
│   ├── utilities/              # Scripts utilitários diversos
│   └── windows/                # Scripts específicos para Windows
│
├── src/                        # Código fonte adicional
│
├── static/                     # Arquivos estáticos globais
│
├── tests/                      # **Testes Globais**
│   ├── data/                   # Dados de teste
│   ├── e2e/                    # Testes end-to-end
│   ├── integration/            # Testes de integração
│   ├── logs/                   # Logs de testes
│   ├── performance/            # Testes de performance
│   ├── scientific/             # Testes científicos
│   ├── unit/                   # Testes unitários
│   └── validation/             # Testes de validação
│
├── tools/                      # Ferramentas de desenvolvimento
│
├── .env                        # Variáveis de ambiente (gitignored)
├── .gitignore                  # Padrões ignorados pelo Git
├── .pre-commit-config.yaml     # Configuração de pre-commit hooks
├── .zenodo.json                # Metadados para Zenodo
├── CHANGELOG.md                # Histórico de mudanças
├── CITATION.cff                # Como citar o projeto
├── CODE_OF_CONDUCT.md          # Código de conduta
├── CONTRIBUTING.md             # Guia de contribuição
├── Dockerfile                  # Dockerfile principal
├── LICENSE                     # Licença MIT
├── Makefile                    # Comandos make
├── README.md                   # Documentação principal
├── VERSION                     # Versão do projeto
├── codemeta.json               # Metadados de software
├── environment.yml             # Ambiente conda
├── next.config.mjs             # Configuração Next.js
├── package.json                # Dependências Node.js
├── postcss.config.js           # Configuração PostCSS
├── pyproject.toml              # Configuração Python moderna
├── pytest.ini                  # Configuração pytest
├── tailwind.config.js          # Configuração TailwindCSS
└── tsconfig.json               # Configuração TypeScript
```

## 📝 Onde Colocar Novos Arquivos

### Documentação

| Tipo | Localização | Exemplo |
|------|-------------|---------|
| Guias de usuário | `docs/` | `USER_GUIDE.md` |
| Arquitetura | `docs/architecture/` | `MICROSERVICES.md` |
| Guias de integração | `docs/guides/integration/` | `MCP_SETUP.md` |
| Referência de API | `docs/reference/` | `API_REFERENCE.md` |
| Segurança | `docs/security/` | `SECURITY_POLICY.md` |
| Progresso/Status | `docs/archive/progress/` | `PLUGIN_COMPLETE.md` |

### Scripts

| Tipo | Localização | Exemplo |
|------|-------------|---------|
| Deploy | `scripts/deployment/` | `deploy-production.sh` |
| Testes | `scripts/testing/` | `run-e2e-tests.sh` |
| Infraestrutura | `scripts/infrastructure/` | `setup-k8s.sh` |
| Utilitários | `scripts/utilities/` | `backup-database.sh` |
| Automação | `scripts/automation/` | `auto-backup.sh` |

### Testes

| Tipo | Localização | Exemplo |
|------|-------------|---------|
| Unitários | `tests/unit/` | `test_calculator.py` |
| Integração | `tests/integration/` | `test_api_integration.py` |
| End-to-end | `tests/e2e/` | `test_full_workflow.py` |
| Performance | `tests/performance/` | `benchmark_api.py` |
| Científicos | `tests/scientific/` | `test_kec_validation.py` |

### Código

| Tipo | Localização | Exemplo |
|------|-------------|---------|
| Backend Darwin | `darwin/backend/kec_unified_api/` | Código principal |
| Frontend Darwin | `darwin/frontend/ui/` | Interface |
| Plugins | `darwin/backend/kec_unified_api/app/plugins/` | Plugins |
| Core futuro | `darwin-core/` | Core independente (submodule) |

### Infraestrutura

| Tipo | Localização | Exemplo |
|------|-------------|---------|
| Kubernetes | `infra/k8s/` ou `k8s/` | `deployment.yaml` |
| Docker | `infra/docker/` ou `docker/` | `docker-compose.yml` |
| Cloudflare | `infra/cloudflare/` | `tunnel-config.yaml` |

## 🚫 O que NÃO Deve Estar na Raiz

### ❌ Evitar na Raiz:

- Documentos de progresso (`*_COMPLETE*.md`, `*_STATUS*.md`)
- Documentos de sessão (`SESSION_*.md`, `WORK_SESSION_*.md`)
- Scripts de deploy/teste (`deploy*.sh`, `test*.sh`)
- Arquivos de teste (`test_*.py`)
- Logs (`*.log`)
- Arquivos temporários (`*.tmp`)

### ✅ Aceitos na Raiz:

- `README.md`
- `LICENSE`
- `CHANGELOG.md`
- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `CITATION.cff`
- Arquivos de configuração essenciais (`package.json`, `pyproject.toml`, etc.)
- Dockerfiles principais

## 🔄 Scripts de Manutenção

Para manter a organização:

```bash
# Verificar organização
./scripts/utilities/check-organization.sh

# Arquivar documentos de progresso automaticamente
./scripts/utilities/archive-progress-docs.sh
```

## 📚 Documentos Importantes

- **REPOSITORY_STRUCTURE.md** (este arquivo): Estrutura do repositório
- **CONTRIBUTING.md**: Como contribuir e onde colocar arquivos
- **docs/QUICK_REFERENCE.md**: Referência rápida
- **docs/reference/TESTING_GUIDE.md**: Guia de testes

## 🎯 Princípios de Organização

1. **Separação de Concerns**: Código, testes, docs, scripts em locais separados
2. **Hierarquia Clara**: Estrutura de diretórios intuitiva
3. **Histórico Preservado**: Arquivos antigos em `docs/archive/`
4. **Convenções Claras**: Nomeação consistente
5. **Gitignore Robusto**: Prevenir commit de arquivos temporários

## 🔍 Como Encontrar Arquivos

### Por Tipo de Documento:

```bash
# Encontrar guias
find docs/guides/ -name "*.md"

# Encontrar documentos arquivados
find docs/archive/ -name "*.md"

# Encontrar scripts de deploy
ls scripts/deployment/
```

### Por Funcionalidade:

```bash
# Backend
cd darwin/backend/kec_unified_api/

# Frontend
cd darwin/frontend/ui/

# Testes
cd tests/

# Infraestrutura
cd infra/
```

## 📞 Suporte

Se tiver dúvidas sobre onde colocar um arquivo:

1. Consulte este documento
2. Veja `CONTRIBUTING.md`
3. Abra uma issue no GitHub

---

**Mantido por:** DARWIN Team  
**Última revisão:** 2025-10-22

