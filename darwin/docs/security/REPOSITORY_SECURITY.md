# 🔒 Como Proteger o Repositório Darwin

## ⚠️ AÇÃO IMEDIATA NECESSÁRIA

O Darwin contém **tecnologia proprietária avaliada em $50-100M**. Este repositório deve ser **PRIVADO** imediatamente.

---

## 🚨 Passo 1: Tornar Repositório Privado no GitHub

### Via Web Interface (RECOMENDADO)

1. **Acesse**: https://github.com/agourakis82/kec-biomaterials-scaffolds
2. **Clique em**: `Settings` (no menu superior)
3. **Role até**: "Danger Zone" (final da página)
4. **Clique em**: `Change visibility`
5. **Selecione**: `Make private`
6. **Digite o nome do repositório** para confirmar: `agourakis82/kec-biomaterials-scaffolds`
7. **Clique em**: `I understand, make this repository private`

### Via GitHub CLI (Alternativo)

```bash
# Instalar gh CLI (se não tiver)
sudo apt install gh

# Login
gh auth login

# Tornar privado
gh repo edit agourakis82/kec-biomaterials-scaffolds --visibility private
```

---

## 🔐 Passo 2: Verificar .gitignore

Arquivos que **NUNCA** devem ser commitados:

```bash
# Verificar se .gitignore está protegendo secrets
cat darwin/.gitignore

# Verificar se há secrets no repositório
git log --all --full-history -- "*.env"
git log --all --full-history -- "*.secret"
git log --all --full-history -- "*token*"
```

---

## 🧹 Passo 3: Limpar Histórico (Se Necessário)

**⚠️ CUIDADO: Isto reescreve o histórico do Git!**

Se você acidentalmente commitou secrets:

```bash
# Backup primeiro!
git clone https://github.com/agourakis82/kec-biomaterials-scaffolds backup-darwin

# Remover arquivo sensível do histórico
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch path/to/secret-file" \
  --prune-empty --tag-name-filter cat -- --all

# Forçar push (APENAS se repositório já estiver privado!)
git push origin --force --all
git push origin --force --tags
```

**Alternativa moderna (BFG Repo-Cleaner)**:

```bash
# Instalar
wget https://repo1.maven.org/maven2/com/madgag/bfg/1.14.0/bfg-1.14.0.jar
alias bfg='java -jar bfg-1.14.0.jar'

# Remover secrets
bfg --delete-files '*.env'
bfg --delete-files '*.secret'
bfg --replace-text passwords.txt  # Lista de senhas para remover

# Limpar
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# Push
git push origin --force --all
```

---

## 👥 Passo 4: Gerenciar Colaboradores

### Adicionar Colaborador de Confiança

```bash
# Via GitHub CLI
gh api repos/agourakis82/kec-biomaterials-scaffolds/collaborators/username \
  -X PUT -f permission=push

# Ou via web: Settings → Collaborators → Add people
```

### Níveis de Acesso

| Nível | Permissões | Uso Recomendado |
|-------|-----------|-----------------|
| Read | Ver código | Revisores externos |
| Write | Push branches | Desenvolvedores confiáveis |
| Admin | Full control | Apenas você (Alexandre) |

---

## 🔑 Passo 5: Proteger Branches

### Proteger `main` e `production`

**Via Web**:
1. Settings → Branches → Add rule
2. Branch name pattern: `main`
3. Ativar:
   - ✅ Require pull request reviews (1 approver)
   - ✅ Require status checks to pass
   - ✅ Include administrators
   - ✅ Restrict who can push (apenas você)

**Via GitHub CLI**:

```bash
# Proteger main
gh api repos/agourakis82/kec-biomaterials-scaffolds/branches/main/protection \
  -X PUT \
  -f required_status_checks='{"strict":true,"contexts":[]}' \
  -f enforce_admins=true \
  -f required_pull_request_reviews='{"required_approving_review_count":1}'
```

---

## 🚫 Passo 6: Configurar GitHub Security Features

### Dependabot Alerts

```bash
# Ativar via web: Settings → Security → Dependabot alerts → Enable
```

### Secret Scanning

```bash
# Ativar via web: Settings → Security → Secret scanning → Enable
```

Isto detecta automaticamente:
- API keys
- AWS credentials
- Private keys
- OAuth tokens

### Code Scanning

```bash
# Criar workflow
mkdir -p .github/workflows
cat > .github/workflows/codeql.yml << 'EOF'
name: "CodeQL"
on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  analyze:
    name: Analyze
    runs-on: ubuntu-latest
    steps:
    - name: Checkout repository
      uses: actions/checkout@v3
    - name: Initialize CodeQL
      uses: github/codeql-action/init@v2
      with:
        languages: python, javascript
    - name: Perform CodeQL Analysis
      uses: github/codeql-action/analyze@v2
EOF
```

---

## 📋 Passo 7: Criar CODEOWNERS

```bash
cat > .github/CODEOWNERS << 'EOF'
# Darwin Code Owners
# Todos os PRs requerem aprovação de @agourakis82

* @agourakis82

# Plugins críticos requerem revisão extra
/darwin/backend/kec_unified_api/app/plugins/meta_discovery/ @agourakis82
/darwin/backend/kec_unified_api/app/plugins/heliobiology/ @agourakis82

# Configuração de segurança
/darwin/backend/kec_unified_api/app/core/security.py @agourakis82
/darwin/backend/kec_unified_api/app/routers/auth.py @agourakis82
EOF
```

---

## 🔍 Passo 8: Auditoria de Segurança

### Verificar Commits Suspeitos

```bash
# Listar todos que já commitaram
git log --format='%aN <%aE>' | sort -u

# Verificar se há commits de pessoas desconhecidas
git log --all --oneline --author="<email-desconhecido>"
```

### Verificar Secrets Acidentais

```bash
# Buscar padrões suspeitos
git grep -i "password\s*=\s*['\"]"
git grep -i "api[_-]?key\s*=\s*['\"]"
git grep -i "secret\s*=\s*['\"]"
git grep -E "darwin_[a-zA-Z0-9]{32,}"
```

---

## 📊 Passo 9: Monitoring & Alerts

### Configurar Notificações

**GitHub**:
1. Settings → Notifications
2. Ativar notificações para:
   - ✅ All activity (seu repo)
   - ✅ Security alerts
   - ✅ Vulnerability alerts

### Webhook para Monitoramento

```bash
# Criar webhook para Slack/Discord
# Settings → Webhooks → Add webhook
# URL: https://hooks.slack.com/services/YOUR/WEBHOOK/URL
# Events: Push, Pull request, Security alert
```

---

## 🆘 Emergency: Repositório Foi Exposto!

### Ação Imediata (< 5 minutos)

1. **Tornar privado IMEDIATAMENTE**
2. **Revogar TODOS os tokens API**
3. **Verificar logs de acesso**:
   ```bash
   # GitHub Insights → Traffic
   # Ver quem clonou/forked
   ```
4. **Contatar GitHub Support** se necessário

### Ação Corretiva (< 1 hora)

1. Gerar novos tokens
2. Atualizar variáveis de ambiente
3. Revisar todo histórico Git
4. Verificar se há forks maliciosos

### Ação Preventiva (< 24 horas)

1. Mudar TODAS as senhas
2. Implementar 2FA em todas as contas
3. Auditoria completa de segurança
4. Documentar incidente

---

## ✅ Checklist Final

Antes de considerar o repositório seguro:

- [ ] Repositório está PRIVADO
- [ ] `.gitignore` protege todos os secrets
- [ ] Não há secrets no histórico Git
- [ ] Branch `main` está protegida
- [ ] Dependabot ativado
- [ ] Secret scanning ativado
- [ ] Code scanning (CodeQL) ativado
- [ ] CODEOWNERS configurado
- [ ] Apenas colaboradores confiáveis têm acesso
- [ ] Notificações de segurança ativadas
- [ ] Backup local do repositório criado
- [ ] Documentação de segurança commitada

---

## 📞 Suporte

**Em caso de dúvidas ou incidente de segurança**:

- Email: agourakis@med.br
- GitHub: @agourakis82
- Emergency: [REDACTED]

---

## 📚 Recursos Adicionais

- [GitHub Security Best Practices](https://docs.github.com/en/code-security)
- [OWASP Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [Git Security Tips](https://git-scm.com/book/en/v2/Git-Tools-Credential-Storage)

---

**Criado em**: 06/10/2025
**Última revisão**: 06/10/2025
**Status**: 🔴 AÇÃO NECESSÁRIA

**⚠️ NÃO COMPARTILHAR ESTE DOCUMENTO PUBLICAMENTE**
