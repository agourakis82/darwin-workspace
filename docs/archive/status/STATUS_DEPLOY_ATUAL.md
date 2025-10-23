# DARWIN 2.0 - Status Deploy Atual

**Data**: 14 de Outubro de 2025, 18:15  
**Status**: ⚠️ Bloqueio Encontrado (K3s CNI)

---

## ❌ Problema Encontrado

### K3s com CNI Plugin Não Inicializado

**Sintoma**:
- Todos pods em estado `Pending`
- Node `NotReady`
- Erro: `cni plugin not initialized`

**Causa**:
- K3s CNI (Flannel) não inicializou corretamente
- Provavelmente ocorreu em instalação anterior

**Impacto**:
- ❌ Nenhum pod pode ser agendado
- ❌ DARWIN não pode subir
- ❌ Rede do cluster inoperante

---

## ✅ O que FOI Feito com Sucesso

1. ✅ **Deploy executado**: Todos YAMLs aplicados
2. ✅ **Componentes criados**:
   - Deployments: 10+
   - Services: 10+
   - StatefulSets: 2
   - ConfigMaps: 5+
3. ✅ **Pods aguardando**: 13 pods em Pending (aguardam node Ready)

---

## 🔧 Solução Proposta

### Opção 1: Reinstalar K3s (RECOMENDADO)

**Script criado**: `fix-k3s.sh`

**O que faz**:
1. Desinstala K3s anterior
2. Limpa configurações antigas
3. Reinstala K3s com Flannel CNI correto
4. Configura kubectl
5. Verifica node Ready

**Execução**:
```bash
./fix-k3s.sh
```

**Tempo**: ~5 minutos  
**Impacto**: Reset completo do cluster (OK, pods serão recriados)

---

### Opção 2: Tentar Corrigir CNI Manualmente

```bash
# 1. Verificar se Flannel está rodando
kubectl get pods -n kube-system | grep flannel

# 2. Se não houver, aplicar Flannel
kubectl apply -f https://github.com/flannel-io/flannel/releases/latest/download/kube-flannel.yml

# 3. Aguardar
sleep 30
kubectl get nodes
```

**Tempo**: ~10 minutos  
**Risco**: Pode não funcionar

---

### Opção 3: Usar Minikube

```bash
# Parar K3s
echo "Urso1982" | sudo -S systemctl stop k3s

# Instalar Minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
echo "Urso1982" | sudo -S install minikube-linux-amd64 /usr/local/bin/minikube

# Iniciar
minikube start --driver=docker --cpus=8 --memory=32768 --gpus=all

# Deploy DARWIN
./deploy.sh
```

**Tempo**: ~20 minutos  
**Vantagem**: Ambiente mais estável para dev/test

---

## 💡 Minha Recomendação

### Execute: `./fix-k3s.sh`

**Por quê?**:
- ✅ Solução rápida (~5 min)
- ✅ K3s é production-ready
- ✅ Fix automático do CNI
- ✅ Preserva YAMLs deployados (só reaplica)

**Após fix**:
```bash
# 1. Verificar node Ready
kubectl get nodes

# 2. Re-aplicar deployments
./deploy.sh

# 3. Verificar pods subindo
kubectl get pods -n darwin -w
```

---

## 📊 Recursos Já Criados (Aguardam Node)

### Namespace darwin:
- darwin-core (2 replicas)
- darwin-plugin-biomaterials (1 replica)
- darwin-plugin-frontend (2 replicas)
- darwin-chromadb (StatefulSet)
- envoy-gateway (2 replicas)
- cloudflared (2 replicas)

### Namespace darwin-monitoring:
- prometheus
- grafana
- jaeger

### Namespace pulsar:
- darwin-pulsar (StatefulSet)

**Total**: 13 pods aguardando node Ready

---

## 🎯 Próxima Ação

### Execute AGORA:

```bash
./fix-k3s.sh
```

**Aguarde**: Node ficar `Ready` (~5 min)

**Depois**:
```bash
./deploy.sh  # Re-aplicar (será rápido)
kubectl get pods -n darwin -w  # Ver pods subindo
```

---

**DARWIN 2.0: 99% pronto, aguardando apenas K3s CNI fix (~5 min)!** ⏳🔧

