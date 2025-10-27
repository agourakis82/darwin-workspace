# 🤖 Guia de Upload via API Hugging Face

**Status:** ✅ Token configurado, scripts prontos  
**Usuário:** `chiuratto-AIgourakis`  
**Data:** 5 de Março de 2025

---

## 🎯 O QUE FOI CRIADO

### Scripts Python Automatizados:

1. **`upload_projetos_hf.py`** (6.0KB) ✅
   - Upload automático dos 3 projetos
   - Cria Spaces no HuggingFace
   - Progress tracking

2. **`atualizar_perfil_hf.py`** (6.6KB) ✅
   - Atualiza README do perfil
   - Menu interativo
   - Ver info do perfil

---

## ⚡ UPLOAD RÁPIDO (1 COMANDO)

### Opção 1: Upload de TODOS os projetos (Recomendado)

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface
python3 upload_projetos_hf.py
```

**O que acontece:**
1. ✅ Verifica autenticação (você já está logado)
2. ✅ Lista os 3 projetos prontos
3. ⏳ Pede confirmação (pressione ENTER)
4. ✅ Cria 3 Spaces:
   - `chiuratto-AIgourakis/brainbert-eeg`
   - `chiuratto-AIgourakis/kec-molecular`
   - `chiuratto-AIgourakis/heliobiology-dashboard`
5. 🎉 Mostra URLs finais

**Tempo:** ~2-3 minutos (depende da velocidade de upload)

---

### Opção 2: Atualizar perfil README

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface
python3 atualizar_perfil_hf.py
```

**Menu interativo:**
```
📋 OPÇÕES:
   1. Ver informações do perfil
   2. Atualizar README do perfil
   3. Sair
```

**Escolha opção 2:**
- Lê `README_PROFILE_HF.md`
- Faz preview
- Pede confirmação
- Upload via API

---

## 📊 VERIFICAR STATUS ATUAL

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface
python3 << 'PYEOF'
from huggingface_hub import HfApi

api = HfApi()
user = api.whoami()

print(f"✅ Usuário: {user['name']}")
print(f"📧 Email: {user.get('email', 'N/A')}")

models = list(api.list_models(author=user['name']))
spaces = list(api.list_spaces(author=user['name']))

print(f"\n📦 Repositórios:")
print(f"   Models: {len(models)}")
print(f"   Spaces: {len(spaces)}")

if spaces:
    print(f"\n🎯 Spaces publicados:")
    for space in spaces:
        print(f"   • {space.id}")
        print(f"     https://huggingface.co/spaces/{space.id}")

PYEOF
```

---

## 🔧 TROUBLESHOOTING

### Erro: "Repository already exists"

**Solução 1: Forçar atualização**
```python
# Editar upload_projetos_hf.py, linha ~33:
create_kwargs["exist_ok"] = True  # Já está configurado ✅
```

**Solução 2: Deletar repo existente**
1. Ir para: `https://huggingface.co/chiuratto-AIgourakis/NOME-DO-REPO/settings`
2. Scroll até final
3. Click "Delete this repository"
4. Rodar script novamente

---

### Erro: "Authentication required"

**Verificar token:**
```bash
huggingface-cli whoami
# ou
hf auth whoami
```

**Se não aparecer seu username:**
```bash
hf auth login
# Cole seu token quando pedir
```

---

### Erro: "File not found"

**Verificar se projetos existem:**
```bash
ls -la /home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface/brainbert-eeg/
ls -la /home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface/kec-molecular/
ls -la /home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface/heliobiology-dashboard/
```

**Cada diretório DEVE ter:**
- `app.py` ✅
- `requirements.txt` ✅
- `README.md` ✅
- `LICENSE` ✅

---

## 🎯 PASSO A PASSO COMPLETO

### 1. Verificar Autenticação (FEITO ✅)
```bash
hf auth whoami
# Output: chiuratto-AIgourakis ✅
```

### 2. Upload dos Projetos (AGORA!)
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface
python3 upload_projetos_hf.py
```

**Aguardar output:**
```
🚀 UPLOAD AUTOMÁTICO - HUGGING FACE
============================================================

📋 PROJETOS PARA UPLOAD:
   1. ✅ brainbert-eeg
      BrainBERT-EEG: Transformer for Brain Signals
      Path: /home/.../brainbert-eeg
   2. ✅ kec-molecular
      KEC Molecular Encoder: Topology for Drug Discovery
      Path: /home/.../kec-molecular
   3. ✅ heliobiology-dashboard
      Heliobiology Dashboard: Real-time Space Weather Health Prediction
      Path: /home/.../heliobiology-dashboard

============================================================
Pressione ENTER para começar o upload (ou Ctrl+C para cancelar)...
```

**Pressione ENTER e aguarde...**

### 3. Aguardar Build dos Spaces (1-2 min cada)

Os Spaces precisam "construir" após o upload:
- ⏳ Installing dependencies (requirements.txt)
- ⏳ Starting Gradio app
- ✅ Running!

**Você pode acompanhar em:**
- https://huggingface.co/spaces/chiuratto-AIgourakis/brainbert-eeg
- https://huggingface.co/spaces/chiuratto-AIgourakis/kec-molecular
- https://huggingface.co/spaces/chiuratto-AIgourakis/heliobiology-dashboard

### 4. Testar Cada Demo

Abrir cada URL e testar:

**BrainBERT-EEG:**
- Gerar synthetic EEG
- Processar
- Ver predições + embeddings

**KEC Molecular:**
- Input SMILES (ex: "CCO" para etanol)
- Calcular KEC
- Ver radar chart + 3D

**Heliobiology:**
- Ver dados solares em tempo real
- Ver correlações de saúde
- Ver plots interativos

### 5. Atualizar Perfil (Opcional)
```bash
python3 atualizar_perfil_hf.py
# Opção 2: Atualizar README
```

### 6. Divulgação (LinkedIn)

Usar template de: `POSTS_DIVULGACAO_HONESTOS.md`

---

## 📊 COMANDOS ÚTEIS

### Ver lista de Spaces
```bash
python3 << 'PYEOF'
from huggingface_hub import HfApi
api = HfApi()
spaces = api.list_spaces(author="chiuratto-AIgourakis")
for space in spaces:
    print(f"• {space.id}: {space.likes} likes")
PYEOF
```

### Deletar um Space
```bash
python3 << 'PYEOF'
from huggingface_hub import HfApi
api = HfApi()
api.delete_repo(
    repo_id="chiuratto-AIgourakis/NOME-DO-SPACE",
    repo_type="space"
)
print("✅ Space deletado")
PYEOF
```

### Atualizar um arquivo específico
```bash
python3 << 'PYEOF'
from huggingface_hub import upload_file

upload_file(
    path_or_fileobj="brainbert-eeg/README.md",
    path_in_repo="README.md",
    repo_id="chiuratto-AIgourakis/brainbert-eeg",
    repo_type="space",
    commit_message="Update README"
)
print("✅ README atualizado")
PYEOF
```

---

## 🎉 APÓS O UPLOAD

### Checklist:

- [ ] 3 Spaces criados ✅
- [ ] Cada Space está "Running" (não "Building")
- [ ] Demos funcionam (testar manualmente)
- [ ] README do perfil atualizado
- [ ] Post no LinkedIn (template pronto)
- [ ] Compartilhar com rede

### URLs Finais:

**Seu Perfil:**
```
https://huggingface.co/chiuratto-AIgourakis
```

**Seus Spaces:**
```
https://huggingface.co/spaces/chiuratto-AIgourakis/brainbert-eeg
https://huggingface.co/spaces/chiuratto-AIgourakis/kec-molecular
https://huggingface.co/spaces/chiuratto-AIgourakis/heliobiology-dashboard
```

---

## 📱 MONITORAMENTO

### Ver estatísticas
```bash
python3 << 'PYEOF'
from huggingface_hub import HfApi
api = HfApi()

spaces = api.list_spaces(author="chiuratto-AIgourakis")
for space in spaces:
    print(f"\n📊 {space.id}")
    print(f"   Likes: {space.likes}")
    print(f"   Created: {space.created_at}")
    print(f"   Last modified: {space.last_modified}")
PYEOF
```

### Ver logs de um Space (se der erro)
1. Ir para: `https://huggingface.co/spaces/chiuratto-AIgourakis/NOME/logs`
2. Ver "Container Logs"
3. Procurar por erros Python

---

## 🚀 VANTAGENS DA API

### vs Upload Manual (Web UI):

| Aspecto | Web UI | API/Script |
|---------|--------|------------|
| **Velocidade** | 5-10 min/projeto | 2-3 min total |
| **Erros** | Manual (copy/paste) | Automático |
| **Repetível** | Não | Sim (rodar novamente) |
| **Batch** | Não (1 por vez) | Sim (todos juntos) |
| **Versionamento** | Manual | Git + script |

---

## 💡 DICAS PRO

### 1. Upload apenas 1 projeto (teste)
```python
# Editar upload_projetos_hf.py
# Comentar projetos 2 e 3 na lista `projects`
```

### 2. Upload privado (teste antes)
```python
# upload_projetos_hf.py, linha ~58:
upload_project(
    project_name=proj["name"],
    project_path=str(proj["path"]),
    repo_type="space",
    sdk="gradio",
    private=True,  # ← Mudar para True
)
```

### 3. Usar hardware GPU (pago)
```python
# upload_projetos_hf.py, linha ~36:
create_kwargs["space_hardware"] = "cpu-basic"  # Gratuito
# ou
create_kwargs["space_hardware"] = "t4-small"   # GPU (pago)
```

---

## ✅ RESUMO EXECUTIVO

**Você está autenticado:** ✅ `chiuratto-AIgourakis`  
**Token válido:** ✅ Sim  
**Projetos prontos:** ✅ 3 (BrainBERT, KEC, Helio)  
**Scripts criados:** ✅ 2 (upload + atualizar perfil)  

**COMANDO PARA PUBLICAR TUDO:**
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface
python3 upload_projetos_hf.py
```

**Tempo total:** ~3 minutos  
**Resultado:** 3 Spaces públicos no ar! 🎉

---

**🚀 PRONTO PARA RODAR AGORA! 🚀**

