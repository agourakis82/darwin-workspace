# ⚡ ChatGPT MCP - Setup Rápido

## 🎯 Configure em 2 Minutos

### URL
```
https://gpt.agourakis.med.br/api/v1/plugins
```

### Autenticação
```
None
```

**Pronto!** 🚀

---

## 📱 Passos no ChatGPT

1. **Settings** → **Beta Features** → **MCP Connectors**
2. **Add Connector**:
   - Name: `DARWIN`
   - URL: `https://gpt.agourakis.med.br/api/v1/plugins`
   - Auth: `None`
3. **Save**

---

## ✅ Teste

Pergunte ao ChatGPT:

```
"List all DARWIN plugins"
```

Deve retornar 10 plugins científicos!

---

## 🎯 10 Plugins

1. Biomaterials (scaffolds, KEC, GNN)
2. HuggingFace (models, vLLM)
3. Heliobiology (solar correlations)
4. Psychiatry (Mental-BERT, clinical)
5. Complex Systems (networks, agents)
6. Internal Medicine (clinical support)
7. Philosophy (argument analysis)
8. **Meta-Discovery** 🚀 (autonomous research)
9. Chemistry (ADMET, drug discovery)
10. Physics (mechanics, quantum, CFD)

**Total**: 103+ endpoints

---

## 🔧 Troubleshooting

### Não funciona?

```bash
# Teste manualmente:
curl https://gpt.agourakis.med.br/api/v1/plugins

# Deve retornar JSON com os 10 plugins
```

Se funcionar aqui, problema é na configuração do ChatGPT (URL incorreta).

---

**Status**: 🟢 PRONTO
**Testado**: ✅ External IP 187.180.190.121
**Data**: 2025-10-06
