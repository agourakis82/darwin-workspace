# 🚀 CI/CD Setup para Darwin Core

## Visão Geral

O Darwin Core utiliza **GitHub Actions** para automação de CI/CD com os seguintes workflows:

### 📋 Workflows Disponíveis

1. **CI - Test** (`ci-test.yml`)
   - Trigger: Pull Requests e push para `develop`
   - Executa: Linting, testes unitários, cobertura de código
   - Status: ✅

2. **CD - Build & Push** (`cd-build-push.yml`)
   - Trigger: Push para `main`, tags `v*.*.*`
   - Executa: Build Docker image, push para GHCR
   - Status: ✅

3. **CD - Deploy to K8s** (`cd-deploy-k8s.yml`)
   - Trigger: Após build bem-sucedido ou manual
   - Executa: Deploy no K8s usando Helm
   - Status: ✅

4. **Helm Lint** (`helm-lint.yml`)
   - Trigger: Changes em `helm/`
   - Executa: Validação Helm charts
   - Status: ✅

5. **Security Scan** (`security-scan.yml`)
   - Trigger: Push, PRs, schedule semanal
   - Executa: Trivy scan, dependency review
   - Status: ✅

## 🔧 Configuração Inicial

### 1. Secrets do GitHub

Configure os seguintes secrets no repositório GitHub:

```bash
# GitHub Settings > Secrets and variables > Actions > New repository secret
```

#### Secrets Obrigatórios:

| Secret | Descrição | Exemplo |
|--------|-----------|---------|
| `KUBE_CONFIG` | Kubeconfig do cluster K8s | (conteúdo do ~/.kube/config) |
| `OPENAI_API_KEY` | API key OpenAI | `sk-...` |
| `DARWIN_API_TOKEN` | Token interno Darwin | `darwin-secret-token` |
| `NOAA_API_KEY` | API key NOAA | `...` (opcional) |
| `NASA_API_KEY` | API key NASA | `...` (opcional) |

#### Secrets Automáticos (já disponíveis):

- `GITHUB_TOKEN`: Gerado automaticamente pelo GitHub Actions

### 2. Habilitar GitHub Container Registry (GHCR)

```bash
# 1. Criar Personal Access Token (PAT)
# GitHub Settings > Developer settings > Personal access tokens > Tokens (classic)
# Scopes: write:packages, read:packages, delete:packages

# 2. Fazer login
echo $GITHUB_TOKEN | docker login ghcr.io -u USERNAME --password-stdin

# 3. Tornar pacote público (opcional)
# GitHub > Packages > darwin-core > Package settings > Change visibility
```

### 3. Configurar Kubeconfig Secret

```bash
# Codificar kubeconfig em base64
cat ~/.kube/config | base64 -w 0

# Adicionar ao GitHub Secrets como KUBE_CONFIG
```

## 🔄 Fluxo de Trabalho

### Development Flow

```mermaid
graph LR
    A[Feature Branch] --> B[Pull Request]
    B --> C[CI Tests]
    C --> D{Pass?}
    D -->|Yes| E[Merge to develop]
    D -->|No| F[Fix & Retry]
    F --> B
```

### Production Flow

```mermaid
graph LR
    A[Merge to main] --> B[Build Docker]
    B --> C[Push to GHCR]
    C --> D[Deploy to K8s Dev]
    D --> E{Manual Approval}
    E -->|Yes| F[Deploy to K8s Prod]
```

## 🎯 Como Usar

### 1. Desenvolvimento Local

```bash
# Criar feature branch
git checkout -b feature/nova-funcionalidade

# Fazer mudanças
git add .
git commit -m "feat: adiciona nova funcionalidade"

# Push e criar PR
git push origin feature/nova-funcionalidade
```

### 2. Pull Request

1. Criar PR para `develop`
2. CI executa automaticamente:
   - Linting (black, isort, flake8)
   - Tests (pytest)
   - Coverage report
3. Revisar e aprovar
4. Merge para `develop`

### 3. Release para Produção

```bash
# Merge develop -> main
git checkout main
git merge develop
git push origin main

# Ou criar tag de versão
git tag -a v2025.1.0 -m "Release 2025.1.0"
git push origin v2025.1.0
```

### 4. Deploy Manual

Para fazer deploy manual para um ambiente específico:

```bash
# Via GitHub UI:
# Actions > CD - Deploy to K8s > Run workflow
# Selecionar branch e environment (dev/prod)
```

## 📊 Monitoramento

### Status dos Workflows

```bash
# Ver status no GitHub
https://github.com/seu-usuario/darwin-core/actions
```

### Badges

Adicione ao README.md:

```markdown
![CI](https://github.com/seu-usuario/darwin-core/workflows/CI%20-%20Test/badge.svg)
![CD](https://github.com/seu-usuario/darwin-core/workflows/CD%20-%20Build%20%26%20Push/badge.svg)
```

## 🛠️ Troubleshooting

### Problema: Build falha no push para GHCR

**Solução**:
```bash
# Verificar permissões do GITHUB_TOKEN
# GitHub Settings > Actions > General > Workflow permissions
# Selecionar "Read and write permissions"
```

### Problema: Deploy falha no K8s

**Solução**:
```bash
# Verificar KUBE_CONFIG
# Testar localmente
kubectl get pods -n darwin

# Verificar secrets
# GitHub Settings > Secrets > Actions
```

### Problema: Testes falhando

**Solução**:
```bash
# Executar localmente
cd darwin-core
pytest tests/ -v

# Verificar dependencies
pip install -r requirements-prod.txt
```

## 🔒 Segurança

### Trivy Scan

- Executa automaticamente em PRs e semanalmente
- Resultados em: GitHub > Security > Code scanning

### Dependency Review

- Analisa dependências em PRs
- Falha se detectar vulnerabilidades moderadas ou críticas

## 📚 Recursos Adicionais

- [GitHub Actions Docs](https://docs.github.com/en/actions)
- [GHCR Docs](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
- [Helm Docs](https://helm.sh/docs/)

## ✅ Checklist de Setup

- [ ] Secrets configurados no GitHub
- [ ] GHCR habilitado e configurado
- [ ] KUBE_CONFIG adicionado aos secrets
- [ ] Workflows testados com PR de teste
- [ ] Deploy manual executado com sucesso
- [ ] Badges adicionados ao README
- [ ] Documentação revisada pela equipe

---

**Última atualização**: 2025-10-27  
**Versão**: 2025.1.0

