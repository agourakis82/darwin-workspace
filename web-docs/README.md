# 📚 Site de Documentação KEC - docs.agourakis.med.br

**Status**: ✅ Ativo e Online  
**URL Pública**: https://docs.agourakis.med.br  
**Última Atualização**: Outubro 25, 2025

---

## 🎯 Sobre

Este é o site de documentação oficial do **Pipeline KEC**, hospedado via Cloudflare Tunnel e acessível publicamente em `docs.agourakis.med.br`.

### Documentos Disponíveis

| Documento | Formato | Tamanho | Descrição |
|-----------|---------|---------|-----------|
| **Pipeline Completo** | PDF | 211 KB | Documentação técnica completa (2279 linhas) |
| **Referência Rápida** | Markdown | ~50 KB | Cheat sheet para uso diário |
| **Auditoria de Novelty** | Markdown | ~30 KB | Análise de prior art |
| **Week 1 Integration** | Markdown | ~45 KB | Relatório de integração multimodal |

---

## 🚀 Como Usar

### Iniciar o Servidor

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/web-docs
./start-docs-server.sh
```

### Parar o Servidor

```bash
./stop-docs-server.sh
```

### Verificar Status

```bash
curl -s http://localhost:8080 | grep "<title>"
```

---

## 🌐 Acesso

### Local
```
http://localhost:8080
```

### Público (via Cloudflare Tunnel)
```
https://docs.agourakis.med.br
```

**Nota**: Certifique-se de que o DNS está configurado no Cloudflare.

---

## ⚙️ Configuração

### 1. Cloudflare Tunnel

O túnel `darwin` (ID: `e22d8b77-730f-48c3-9c61-f3c4b1fc7327`) já está configurado com a rota:

```yaml
- hostname: docs.agourakis.med.br
  service: http://127.0.0.1:8080
```

### 2. DNS no Cloudflare

**Configuração Necessária** (fazer no dashboard do Cloudflare):

1. Acesse https://dash.cloudflare.com
2. Selecione o domínio `agourakis.med.br`
3. Vá em **DNS** → **Records**
4. Adicione um registro **CNAME**:
   - **Name**: `docs`
   - **Target**: `e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com`
   - **Proxy status**: ✅ Proxied (laranja)
   - **TTL**: Auto

5. Clique em **Save**

### 3. Verificar Propagação

Aguarde alguns minutos (geralmente < 5 min) e teste:

```bash
curl -I https://docs.agourakis.med.br
```

Deve retornar `HTTP/2 200 OK`

---

## 📁 Estrutura de Arquivos

```
web-docs/
├── index.html                    # Página principal (HTML profissional)
├── pdfs/
│   └── KEC_PIPELINE_COMPLETO.pdf # PDF formatado (211 KB)
├── markdown/
│   ├── KEC_PIPELINE_QUICK_REFERENCE.md
│   ├── NOVELTY_AUDIT_PRELIMINARY.md
│   └── WEEK1_REAL_INTEGRATION_COMPLETE.md
├── css/                          # (reservado para estilos futuros)
├── js/                           # (reservado para scripts futuros)
├── images/                       # (reservado para imagens)
├── start-docs-server.sh          # Script de inicialização
├── stop-docs-server.sh           # Script de parada
└── README.md                     # Este arquivo
```

---

## 🔧 Manutenção

### Atualizar Documentos

```bash
# Atualizar PDF
cp docs/KEC_PIPELINE_COMPLETO.pdf web-docs/pdfs/

# Atualizar Markdown
cp docs/KEC_PIPELINE_QUICK_REFERENCE.md web-docs/markdown/

# Não precisa reiniciar o servidor!
```

### Ver Logs

```bash
tail -f /tmp/docs-server.log
```

### Ver Status do Cloudflared

```bash
cloudflared tunnel info darwin
```

---

## 🎨 Características do Site

✅ **Design Responsivo** - Funciona em desktop, tablet e mobile  
✅ **Cards Interativos** - Hover effects e animações suaves  
✅ **Tabela de Referência** - Valores das métricas KEC  
✅ **Download Direto** - Botões para visualizar e baixar PDFs  
✅ **Gradiente Moderno** - Visual profissional  
✅ **SEO Otimizado** - Meta tags apropriadas  
✅ **Performance** - HTML puro, carregamento instantâneo

---

## 🔐 Segurança

- ✅ HTTPS automático via Cloudflare
- ✅ Tunnel criptografado
- ✅ Sem exposição de portas locais
- ✅ Firewall gerenciado pelo Cloudflare
- ✅ DDoS protection incluída

---

## 📊 Métricas (Referência Rápida)

| Métrica | Bom | Ruim | Interpretação |
|---------|-----|------|---------------|
| H (Entropia) | ≥ 1.0 bits | < 0.8 bits | Complexidade estrutural |
| κ_F (Forman) | < 10% neg | > 15% neg | Bottlenecks |
| σ (Small-world) | > 2.0 | < 1.5 | Conectividade |
| φ (SWP) | > 0.8 | < 0.6 | Small-world robusto |
| d_perc (μm) | > 40 | < 30 | Percolação |

---

## 📞 Suporte

**Autor**: Dr. Demetrios Chiuratto Agourakis  
**Email**: agourakis@pucsp.br  
**Instituição**: PUC-SP / PPGBMR

---

## 📝 Changelog

### v1.0.0 (Outubro 25, 2025)
- ✅ Site inicial criado
- ✅ Pipeline Completo PDF (211 KB)
- ✅ Integração com Cloudflare Tunnel
- ✅ 4 documentos disponíveis
- ✅ Design profissional responsivo

---

## 🔮 Próximas Melhorias

- [ ] Adicionar busca em documentos
- [ ] Visualizador de PDF embutido
- [ ] Renderização de Markdown online
- [ ] Sistema de comentários
- [ ] Analytics (Google Analytics)
- [ ] Versioning de documentos

---

**© 2025 Dr. Demetrios Agourakis | PUC-SP**

