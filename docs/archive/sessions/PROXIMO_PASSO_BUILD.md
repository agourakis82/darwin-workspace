# DARWIN 2.0 - Próximo Passo: Build Images

**Data**: 14 de Outubro de 2025, 19:32  
**Status**: ✅ K3s Ready, ⏳ Images Precisam Build

---

## ✅ Progresso Atual

### Infraestrutura
- ✅ K3s instalado e **Ready**
- ✅ Node funcional
- ✅ CNI (Flannel) operacional
- ✅ Namespace darwin criado
- ✅ YAMLs deployados

### Pods Status
```
darwin-core: ErrImagePull (aguarda build)
biomaterials: Pending (aguarda build)
chromadb: Pending (aguarda PVC)
envoy-gateway: ContainerCreating ✅
prometheus: ContainerCreating ✅
grafana: ContainerCreating ✅
```

---

## 🐳 Imagens Que Precisam Build

### 1. darwin-core:2.0.0 (ESSENCIAL)

**Dockerfile**: `darwin-core/Dockerfile`  
**Tempo estimado**: ~10-15 min  
**Tamanho**: ~500 MB

**Build**:
```bash
docker build -t darwin-core:2.0.0 darwin-core/
```

**Importar para K3s**:
```bash
docker save darwin-core:2.0.0 | sudo k3s ctr images import -
```

---

### 2. darwin-plugin-biomaterials:2.0.0 (ESSENCIAL)

**Dockerfile**: `darwin-plugin-biomaterials/Dockerfile`  
**Tempo estimado**: ~15-20 min (tem deps científicas)  
**Tamanho**: ~1.5 GB

**Build**:
```bash
docker build -t darwin-plugin-biomaterials:2.0.0 darwin-plugin-biomaterials/
```

**Importar para K3s**:
```bash
docker save darwin-plugin-biomaterials:2.0.0 | sudo k3s ctr images import -
```

---

### 3. darwin-plugin-frontend:2.0.0 (OPCIONAL)

**Dockerfile**: `darwin-plugin-frontend/Dockerfile`  
**Tempo estimado**: ~20-25 min (npm build)  
**Tamanho**: ~300 MB

**Pode pular por enquanto** - Frontend é opcional

---

## ⚡ Script Automático

**Arquivo**: `build-images.sh` (já criado)

**Execução**:
```bash
chmod +x build-images.sh
./build-images.sh
```

**Tempo total**: ~25-35 min  
**Requer**: Docker rodando

---

## 🎯 Alternativa: Usar Imagens Públicas

Se você não quiser fazer build local, pode:

### Opção A: Pull de Registry Público (Futuro)

```bash
# Quando publicar no DockerHub
docker pull agourakis/darwin-core:2.0.0
docker pull agourakis/darwin-plugin-biomaterials:2.0.0
```

### Opção B: Modo Dev sem Docker

Rodar serviços direto com uvicorn:

```bash
# Core
cd darwin-core
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8090

# Biomaterials (outro terminal)
cd darwin-plugin-biomaterials
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

---

## 💡 Minha Recomendação

### Para ter DARWIN completo HOJE:

**Execute build das imagens** (~35 min):

```bash
./build-images.sh
```

**Aguarde builds** ☕

**Depois pods vão subir automaticamente!**

---

### Para testar rápido SEM esperar builds:

**Modo dev direto** (sem K8s):

```bash
# Terminal 1: Core
cd darwin-core
python -m uvicorn app.main:app --reload --port 8090

# Terminal 2: Test
curl http://localhost:8090/health
```

---

## 📊 Tempo Estimado

### Build + Deploy Completo:
- Build images: ~35 min
- Pods subindo: ~5 min
- Verificação: ~5 min
- **TOTAL: ~45 min** ⏱️

### Modo Dev Direto:
- Setup venv: ~5 min
- Install deps: ~10 min
- Start services: ~2 min
- **TOTAL: ~17 min** ⚡

---

## 🎯 Próxima Ação

**Escolha**:

**A)** Build images (~35 min) → Deploy K8s completo  
**B)** Modo dev direto (~17 min) → Testar Core sem K8s

**Me diga qual prefere e eu executo!** 🚀

