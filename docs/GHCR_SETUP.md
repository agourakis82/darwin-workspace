# GitHub Container Registry (GHCR) Setup

Guia passo-a-passo para configurar GitHub Container Registry para Darwin Core 2025.

## 🎯 Objetivo

Configurar GHCR como registry para Docker images do Darwin, permitindo push/pull de images privadas ou públicas.

## 📋 Pré-requisitos

- Conta GitHub (github.com/agourakis82)
- Docker instalado localmente
- kubectl configurado com cluster K3s

## 🔑 Passo 1: Criar Personal Access Token (PAT)

1. Acesse: https://github.com/settings/tokens
2. Click em **"Generate new token"** → **"Generate new token (classic)"**
3. Configure:
   - **Note**: `Darwin GHCR Push/Pull`
   - **Expiration**: `No expiration` (ou 1 ano)
   - **Scopes**: Marque as seguintes permissões:
     - ✅ `write:packages` - Upload packages
     - ✅ `read:packages` - Download packages  
     - ✅ `delete:packages` - Delete packages (opcional)
     - ✅ `repo` - Full control of private repositories (se repo privado)

4. Click em **"Generate token"**
5. **COPIE O TOKEN AGORA** - ele não será mostrado novamente!

Exemplo de token: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

## 🐳 Passo 2: Login Docker no GHCR

```bash
# Exportar token (substitua pelo seu token real)
export GHCR_TOKEN="ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# Login no GHCR
echo $GHCR_TOKEN | docker login ghcr.io -u agourakis82 --password-stdin

# Validar login
docker info | grep ghcr.io
```

Você deve ver:
```
Registry: https://ghcr.io/v2/
```

## 📦 Passo 3: Testar Push de Imagem

```bash
# Pull imagem teste
docker pull hello-world

# Tag para GHCR
docker tag hello-world ghcr.io/agourakis82/hello-test:latest

# Push para GHCR
docker push ghcr.io/agourakis82/hello-test:latest
```

Se funcionar, você verá:
```
The push refers to repository [ghcr.io/agourakis82/hello-test]
latest: digest: sha256:xxxx size: 525
```

## 🔐 Passo 4: Criar ImagePullSecret no Kubernetes

Este secret permite que o K3s faça pull de images privadas do GHCR:

```bash
# Criar secret no namespace darwin
kubectl create secret docker-registry ghcr-secret \
  --docker-server=ghcr.io \
  --docker-username=agourakis82 \
  --docker-password=$GHCR_TOKEN \
  --docker-email=agourakis82@github.com \
  -n darwin

# Verificar secret criado
kubectl get secret ghcr-secret -n darwin
```

## 📝 Passo 5: Configurar Deployment para Usar Secret

No arquivo `deployment.yaml`, adicione:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darwin-core
  namespace: darwin
spec:
  template:
    spec:
      imagePullSecrets:
      - name: ghcr-secret  # <-- Adicionar aqui
      containers:
      - name: darwin-core
        image: ghcr.io/agourakis82/darwin-core:latest
```

## ✅ Passo 6: Validar Setup Completo

```bash
# 1. Verificar login Docker
docker pull ghcr.io/agourakis82/hello-test:latest

# 2. Verificar secret no K8s
kubectl describe secret ghcr-secret -n darwin

# 3. Testar pull dentro do cluster
kubectl run test-ghcr -n darwin \
  --image=ghcr.io/agourakis82/hello-test:latest \
  --overrides='{"spec":{"imagePullSecrets":[{"name":"ghcr-secret"}]}}' \
  --rm -it --restart=Never

# Se funcionar, verá: "Hello from Docker!"
```

## 🚀 Uso no Dia-a-Dia

### Build e Push Darwin Core

```bash
cd darwin-core

# Build
docker build -t ghcr.io/agourakis82/darwin-core:latest .
docker build -t ghcr.io/agourakis82/darwin-core:v2.0.0 .

# Push
docker push ghcr.io/agourakis82/darwin-core:latest
docker push ghcr.io/agourakis82/darwin-core:v2.0.0
```

### Deploy no K8s

```bash
# Apply deployment (já configurado com imagePullSecrets)
kubectl apply -f k8s/darwin-core/deployment.yaml

# Verificar pull da imagem
kubectl describe pod -n darwin darwin-core-xxx | grep -A5 "Events:"
```

## 🔄 Atualizar Token Expirado

Se o token expirar, criar novo e atualizar secret:

```bash
# Deletar secret antigo
kubectl delete secret ghcr-secret -n darwin

# Criar novo com token atualizado
export GHCR_TOKEN="ghp_NOVO_TOKEN_AQUI"
kubectl create secret docker-registry ghcr-secret \
  --docker-server=ghcr.io \
  --docker-username=agourakis82 \
  --docker-password=$GHCR_TOKEN \
  -n darwin
```

## 🌐 Tornar Imagem Pública (Opcional)

Se quiser que a imagem seja pública (sem necessidade de autenticação):

1. Acesse: https://github.com/agourakis82?tab=packages
2. Click no package (ex: `darwin-core`)
3. **Package settings** → **Change visibility** → **Public**

Após público, não precisa de `imagePullSecrets` no deployment.

## 🗑️ Limpar Imagens Antigas

```bash
# Listar todas as tags
docker images ghcr.io/agourakis82/darwin-core

# Deletar tag local
docker rmi ghcr.io/agourakis82/darwin-core:old-tag

# Deletar no registry (via API ou interface web GitHub)
```

## 🐛 Troubleshooting

### Erro: "unauthorized: unauthenticated"

```bash
# Re-login
docker logout ghcr.io
echo $GHCR_TOKEN | docker login ghcr.io -u agourakis82 --password-stdin
```

### Erro: "pull access denied"

- Verificar se token tem permissão `read:packages`
- Verificar se imagem existe: https://github.com/agourakis82?tab=packages
- Verificar se secret está correto: `kubectl get secret ghcr-secret -n darwin -o yaml`

### Erro: "ImagePullBackOff" no pod

```bash
# Ver logs detalhados
kubectl describe pod darwin-core-xxx -n darwin

# Verificar secret
kubectl get secret ghcr-secret -n darwin

# Recriar secret se necessário (ver "Atualizar Token Expirado")
```

## 📚 Referências

- [GHCR Documentation](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
- [Kubernetes ImagePullSecrets](https://kubernetes.io/docs/tasks/configure-pod-container/pull-image-private-registry/)
- [Docker Login](https://docs.docker.com/engine/reference/commandline/login/)

---

**Status**: ✅ Setup completo
**Data**: 2025-10-27
**Versão**: Darwin Core 2025

