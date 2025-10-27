# 🚀 Guia de Upload para Hugging Face

**Tempo estimado:** 15-30 minutos  
**Dificuldade:** Fácil (interface web)

---

## PASSO 1: Setup da Conta (5 min)

### 1.1 Confirmar Conta Pro
- Acesse: https://huggingface.co/settings/billing
- Confirme que tem conta **Pro** ativa
- Se não tiver, upgrade (necessário para Spaces ilimitados)

### 1.2 Configurar Profile
- Acesse: https://huggingface.co/settings/profile
- **Display Name:** Demetrios Chiuratto Agourakis
- **Username:** chiuratto-AIgourakis (confirmar que está disponível)
- **Bio:** 
```
MD '26 | Chemical Eng | MSc Biomedical Eng @ PUC-SP | KEC framework creator | Multi-domain AI: topology + neuroscience + heliobiology + complex systems | Darwin platform builder 🧬⚗️🧠
```

### 1.3 Adicionar Links
- **GitHub:** https://github.com/Agourakis82
- **Scholar:** [Seu Google Scholar URL]
- **ORCID:** [Seu ORCID URL]
- **LinkedIn:** https://www.linkedin.com/in/demetrios-chiuratto-agourakis-50b8a9169/
- **Twitter/X:** https://x.com/DAgourakis

### 1.4 Avatar
- Upload foto profissional (recomendado 400x400px)

### 1.5 Profile README
- Criar arquivo README.md no profile
- Copiar conteúdo de: `/home/agourakis82/workspace/kec-biomaterials-scaffolds/huggingface/HF_PROFILE_README.md`
- Colar na página de profile

---

## PASSO 2: Upload Space 1 - BrainBERT-EEG (5 min)

### 2.1 Criar Space
1. Acesse: https://huggingface.co/new-space
2. **Space name:** `brainbert-eeg`
3. **Owner:** chiuratto-AIgourakis
4. **License:** MIT
5. **SDK:** Gradio
6. **Hardware:** CPU basic (grátis)
7. **Visibility:** Public
8. Clique **"Create Space"**

### 2.2 Upload Arquivos
Na interface do Space, clique em **"Files"** → **"Add file"** → **"Upload files"**

Arraste os seguintes arquivos:
- `huggingface/brainbert-eeg/app.py`
- `huggingface/brainbert-eeg/brain_transformer_v2.py`
- `huggingface/brainbert-eeg/requirements.txt`
- `huggingface/brainbert-eeg/README.md`
- `huggingface/brainbert-eeg/VALIDATION_REPORT.md`
- `huggingface/brainbert-eeg/LICENSE`

Clique **"Commit changes to main"**

### 2.3 Aguardar Build
- O Space vai fazer build automaticamente (~2-3 min)
- Acompanhe o log em **"Build logs"**
- Quando aparecer **"Running"**, está pronto!

### 2.4 Testar
- Clique na aba **"App"**
- Teste os sliders e botão "Analyze EEG"
- Verifique se os gráficos aparecem

---

## PASSO 3: Upload Space 2 - Heliobiology Dashboard (5 min)

### 3.1 Criar Space
1. Acesse: https://huggingface.co/new-space
2. **Space name:** `heliobiology-dashboard`
3. **Owner:** chiuratto-AIgourakis
4. **License:** MIT
5. **SDK:** Gradio
6. **Hardware:** CPU basic (grátis)
7. **Visibility:** Public
8. Clique **"Create Space"**

### 3.2 Upload Arquivos
Arraste os seguintes arquivos:
- `huggingface/heliobiology-dashboard/app.py`
- `huggingface/heliobiology-dashboard/requirements.txt`
- `huggingface/heliobiology-dashboard/README.md`
- `huggingface/heliobiology-dashboard/LICENSE`

Clique **"Commit changes to main"**

### 3.3 Aguardar Build
- Build automático (~2-3 min)
- Quando **"Running"**, está pronto!

### 3.4 Testar
- Clique **"App"**
- Verifique se os gráficos de Kp index, solar wind e mapas aparecem
- Clique em **"Refresh Data"** para testar API NOAA

---

## PASSO 4: Upload Space 3 - KEC Molecular (5 min)

### 4.1 Criar Space
1. Acesse: https://huggingface.co/new-space
2. **Space name:** `kec-molecular`
3. **Owner:** chiuratto-AIgourakis
4. **License:** MIT
5. **SDK:** Gradio
6. **Hardware:** CPU basic (grátis)
7. **Visibility:** Public
8. Clique **"Create Space"**

### 4.2 Upload Arquivos
Arraste os seguintes arquivos:
- `huggingface/kec-molecular/app.py`
- `huggingface/kec-molecular/requirements.txt`
- `huggingface/kec-molecular/README.md`
- `huggingface/kec-molecular/LICENSE`

Clique **"Commit changes to main"**

### 4.3 Aguardar Build
- Build automático (~2-3 min)
- Quando **"Running"**, está pronto!

### 4.4 Testar
- Clique **"App"**
- Ajuste sliders (porosity, pore size, connectivity)
- Clique **"Analyze Scaffold"**
- Verifique gráficos: radar, bars, 3D viz

---

## PASSO 5: Verificação Final (5 min)

### 5.1 Checklist de Qualidade
Para cada Space, verificar:

- [ ] README aparece corretamente na página principal
- [ ] App carrega sem erros
- [ ] Todas as visualizações funcionam
- [ ] Sliders/inputs interativos funcionam
- [ ] Botões funcionam
- [ ] Não há erros no console (F12)

### 5.2 Se houver erros:
1. Clique em **"Logs"** para ver o erro
2. Edite o arquivo problemático
3. Commit novamente (rebuild automático)

### 5.3 URLs finais:
- BrainBERT: https://huggingface.co/spaces/chiuratto-AIgourakis/brainbert-eeg
- Heliobiology: https://huggingface.co/spaces/chiuratto-AIgourakis/heliobiology-dashboard
- KEC Molecular: https://huggingface.co/spaces/chiuratto-AIgourakis/kec-molecular

---

## PASSO 6: Divulgação (15-20 min)

### 6.1 LinkedIn Post
Copie o template de: `huggingface/POSTS_DIVULGACAO.md` (seção LinkedIn)

**Quando postar:**
- Melhor horário: 8h-10h ou 17h-19h (horário BR)
- Terça, quarta ou quinta (mais engajamento)

### 6.2 Twitter/X Thread
Copie o template de: `huggingface/POSTS_DIVULGACAO.md` (seção Twitter)

**Dica:** Poste primeiro no LinkedIn, depois no Twitter (30 min depois)

### 6.3 Reddit Posts
**r/MachineLearning:**
- Template em: `huggingface/POSTS_DIVULGACAO.md` (seção Reddit ML)
- Adicionar flair: **[Project]**

**r/Biomaterials:**
- Template em: `huggingface/POSTS_DIVULGACAO.md` (seção Reddit Biomaterials)
- Adicionar flair: **Tool/Resource** (se disponível)

---

## TROUBLESHOOTING

### Problema: Space não faz build
**Solução:**
1. Verifique `requirements.txt` (sem typos)
2. Verifique se `app.py` tem `demo.launch()` no final
3. Olhe o build log para erro específico

### Problema: Visualizações não aparecem
**Solução:**
1. Verifique se Plotly está em `requirements.txt`
2. Teste localmente primeiro: `python app.py`
3. Verifique console do navegador (F12)

### Problema: API NOAA falha
**Solução:**
- **Heliobiology Dashboard** tem fallback synthetic data
- Se API falhar, app ainda funciona (dados simulados)

### Problema: App muito lento
**Solução:**
1. Upgrade para **CPU upgrade** (US$0.03/hora)
2. Ou otimize código (reduzir cálculos pesados)

---

## MÉTRICAS DE SUCESSO (Primeiras 48h)

### Acompanhe:
1. **Space visits** (analytics no próprio Space)
2. **GitHub stars** (https://github.com/Agourakis82/kec-biomaterials-scaffolds)
3. **LinkedIn views** (analytics do post)
4. **Twitter impressions** (analytics do tweet)

### Targets:
- **100-300 visits** nos Spaces
- **+5-10 GitHub stars**
- **200-500 LinkedIn views**
- **500-2,000 Twitter impressions**

---

## PRÓXIMOS PASSOS (Pós-Launch)

### Semana 1:
- [ ] Responder comentários/issues (<24h)
- [ ] Agradecer compartilhamentos
- [ ] Monitorar feedback

### Semana 2-4:
- [ ] Escrever blog post (Towards Data Science)
- [ ] Criar vídeo demo (YouTube)
- [ ] Validar BrainBERT no ZuCo real

### Mês 2-3:
- [ ] Darwin API pública
- [ ] Multi-Modal Diagnostic Assistant
- [ ] Colaborações (responder propostas)

---

**Boa sorte com o lançamento! 🚀**

**Tempo total:** 30 minutos para ter 3 projetos AO VIVO no Hugging Face!

