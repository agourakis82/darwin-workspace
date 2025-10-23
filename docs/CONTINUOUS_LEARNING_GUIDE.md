# 🧠 DARWIN Continuous Learning - Seu Segundo Cérebro Digital

**Criado**: 14 de Outubro de 2025  
**Objetivo**: Transformar DARWIN em extensão neural do seu cérebro que aprende continuamente

---

## 🎯 Visão Geral

DARWIN agora possui **aprendizado contínuo automático** que:

✅ Aprende com TODAS suas interações (ChatGPT, Claude, Gemini, Copilot, Claude-Code)  
✅ Identifica seus padrões de pensamento e pesquisa  
✅ Antecipa suas necessidades antes de você pedir  
✅ Personaliza resultados baseado no SEU perfil único  
✅ Conecta conhecimentos cross-domain como VOCÊ faz  
✅ Vira extensão digital do seu cérebro ao longo do tempo  

---

## 🚀 Como Funciona

### Fluxo Automático

```
VOCÊ interage com IA em qualquer plataforma
    ↓
MCP/Custom GPT salva no DARWIN
    ↓
Continuous Learning registra interação
    ↓
A cada 50 interações: treina modelos ML
    ↓
DARWIN personaliza resultados para VOCÊ
    ↓
Ciclo se repete (aprendizado contínuo!)
```

### O Que É Registrado

**Toda vez que você**:
- 💾 Salva uma memória (`/api/v1/memory/save`)
- 🔍 Busca algo (`/api/v1/memory/search`)
- 📊 Dá feedback sobre resultados
- 💬 Conversa via Custom GPT/MCP

**Sistema aprende**:
- Domínios que te interessam mais
- Horários que você pesquisa cada assunto
- Plataformas que prefere por tipo de tarefa
- Conexões cross-domain que você faz
- Profundidade vs exploração em cada área

---

## 📊 Seu Perfil de Aprendizado

### Ver Perfil Completo

```bash
curl http://localhost:8090/api/v1/memory/profile | python3 -m json.tool
```

**Retorna**:
```json
{
  "user_id": "agourakis",
  "domain_preferences": {
    "biomaterials": 45.2,
    "chemistry": 32.1,
    "psychiatry": 18.5,
    "research": 67.8
  },
  "platform_by_task": {
    "biomaterials": "claude-code",
    "research": "chatgpt",
    "medicine": "gemini"
  },
  "active_hours": [9, 10, 11, 14, 15, 16, 20, 21],
  "expertise_areas": ["biomaterials", "research"],
  "learning_areas": ["psychiatry", "chemistry"],
  "cross_domain_links": {
    "biomaterials-chemistry": 15.0,
    "psychiatry-neuroscience": 8.0
  },
  "total_interactions": 342,
  "last_updated": "2025-10-14T14:30:00Z"
}
```

### Interpretação

**domain_preferences**: 
- Scores mais altos = tópicos que você mais pesquisa
- Sistema usa isso para rankear resultados

**expertise_areas**: 
- Áreas onde você tem muitas interações profundas
- Sistema assume que você sabe muito e mostra conteúdo avançado

**learning_areas**: 
- Áreas que você está explorando
- Sistema sugere conteúdo introdutório e explica mais

**cross_domain_links**: 
- Conexões que VOCÊ faz entre áreas
- Ex: Você sempre pesquisa biomaterials → chemistry juntos
- Sistema sugere links relacionados automaticamente

---

## 💡 Sugestões Proativas

### Receber Sugestões

```bash
# Sem contexto (sugestões gerais)
curl http://localhost:8090/api/v1/memory/suggestions

# Com contexto (sugestões específicas)
curl "http://localhost:8090/api/v1/memory/suggestions?context=biomaterials"
```

**Exemplo de resposta**:
```json
{
  "suggestions": [
    "Você geralmente pesquisa biomaterials às 14h. Quer ver atualizações?",
    "Novas descobertas em psychiatry podem te interessar!",
    "Você frequentemente conecta biomaterials com chemistry. Quer explorar essa conexão?"
  ]
}
```

### Quando Usar

- **Manhã**: Pega sugestões para o dia
- **Antes de pesquisar**: Vê se DARWIN já antecipou o que você quer
- **Fim do dia**: Revisa o que pode ter perdido

---

## 🎯 Busca Personalizada

### Como Funciona

Quando você busca algo, DARWIN agora:

1. **Busca semântica normal** (ChromaDB)
2. **Calcula relevância pessoal** para cada resultado
3. **Re-rankeia** baseado no SEU perfil
4. **Aplica boosts**:
   - +10% se domínio é sua expertise
   - +5% se plataforma favorita
   - +1-15% se conexão cross-domain conhecida

### Exemplo Prático

```bash
# Você busca "scaffold biocompatível"
curl -X POST http://localhost:8090/api/v1/memory/search \
  -H "Content-Type: application/json" \
  -d '{"query": "scaffold biocompatível", "top_k": 5}'
```

**Antes** (sem personalização):
```
1. Artigo genérico sobre scaffolds (score: 0.85)
2. Sua pesquisa antiga sobre PCL (score: 0.82)
3. Estudo sobre degradação (score: 0.80)
```

**Depois** (com seu perfil):
```
1. Sua pesquisa antiga sobre PCL (score: 0.95) ← VOCÊ criou, boost!
2. Artigo conectando chemistry+biomaterials (score: 0.92) ← Conexão que você faz!
3. Estudo sobre degradação (score: 0.88) ← Sua área de expertise, boost!
```

---

## 📈 Dar Feedback (Acelera Aprendizado!)

### Registrar Feedback

```bash
curl -X POST http://localhost:8090/api/v1/memory/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "query": "scaffold biocompatível",
    "result_position": 0,
    "helpful": true,
    "copied": true
  }'
```

**Parâmetros**:
- `result_position`: Qual resultado você clicou (0-9)
- `helpful`: Se foi útil
- `copied`: Se copiou o conteúdo (indica alta relevância!)

**Impacto**:
- Sistema aprende que resultado na posição 0 é relevante para essa query
- Próximas buscas similares vão rankear esse tipo de resultado mais alto
- Acelera convergência do modelo para suas preferências

---

## 🔄 Re-treinamento Automático

### Quando Acontece

Sistema re-treina automaticamente quando:
- ✅ Tem ≥50 interações registradas
- ✅ Passaram ≥24 horas desde último treino
- ✅ Não está treinando no momento

### O Que é Treinado

**3 modelos ML**:

1. **Preference Model** (GradientBoostingRegressor)
   - Prediz relevância de conteúdo para você
   - Features: domínio, plataforma, hora, comportamento passado
   - Target: score de relevância (0-1)

2. **Topic Classifier** (RandomForestClassifier)
   - Classifica domínio de queries automaticamente
   - Ajuda a entender contexto mesmo sem especificar domínio

3. **Clustering Model** (DBSCAN)
   - Agrupa seus tópicos de pesquisa
   - Identifica expertise areas vs learning areas

### Logs de Treinamento

```
2025-10-14 14:30:15 - 🚀 Starting model retraining...
2025-10-14 14:30:18 - 🎓 Expertise: ['biomaterials', 'research'] | 📚 Learning: ['psychiatry']
2025-10-14 14:30:19 - 🎨 Personal embedding bias created
2025-10-14 14:30:20 - ✅ Models retrained successfully | samples=342 | clusters=8
```

---

## 🧪 Casos de Uso

### 1. Pesquisa Cross-Domain

**Cenário**: Você está explorando conexão entre biomaterials e psychiatry

**Como DARWIN aprende**:
```python
# Você busca "biomaterials" às 10h
# 30 min depois busca "psychiatry neuroplasticity"
# DARWIN detecta: você conectou biomaterials ↔ psychiatry

# Próxima vez que buscar biomaterials:
# Sistema sugere: "Quer ver conexões com psychiatry?"
```

### 2. Workflow de Pesquisa

**Cenário**: Você sempre pesquisa literatura → experimenta → analisa dados

**Como DARWIN aprende**:
```python
# Padrão detectado:
# 09h-11h: Q1 Scholar (literatura)
# 14h-16h: Biomaterials (experimentos)  
# 20h-22h: Data analysis (resultados)

# Sistema sugere proativamente:
# "9h: Papers novos de biomaterials disponíveis!"
# "14h: Quer revisar protocolos de experimento?"
# "20h: Datasets prontos para análise!"
```

### 3. Profundidade vs Exploração

**Cenário**: Biomaterials = expertise, Chemistry = aprendendo

**Como DARWIN adapta**:
```python
# Busca "scaffold porosity":
# - Mostra papers avançados (você é expert)
# - Assume conhecimento prévio
# - Foca em cutting-edge research

# Busca "retrosynthesis":
# - Mostra tutoriais introdutórios
# - Explica conceitos básicos
# - Sugere cursos/reviews
```

---

## 📊 Métricas de Aprendizado

### Verificar Métricas

```bash
curl http://localhost:8090/api/v1/memory/profile | jq '.metrics'
```

**Retorna**:
```json
{
  "total_interactions": 342,
  "trainings_performed": 7,
  "prediction_accuracy": 0.87,
  "user_satisfaction_score": 0.92
}
```

**Interpretação**:
- `prediction_accuracy`: Quão bem modelo prediz suas preferências (0-1)
- `user_satisfaction_score`: Baseado em feedback positivo (0-1)
- Meta: Ambos > 0.85 indica que sistema está bem calibrado

---

## 🎯 Próximos Passos

### Após 1 Semana de Uso

- [ ] Ver perfil (`/memory/profile`)
- [ ] Identificar domínios de expertise
- [ ] Verificar conexões cross-domain aprendidas
- [ ] Comparar busca antes vs depois

### Após 1 Mês

- [ ] Sistema deve ter ≥500 interações
- [ ] Accuracy deve estar > 0.85
- [ ] Sugestões devem ser relevantes > 80% do tempo
- [ ] Busca personalizada visivelmente melhor

### Melhorias Futuras

**Implementar**:
- [ ] Fine-tuning de Sentence Transformer com seu perfil
- [ ] Embedding space personalizado
- [ ] Predição de próxima query
- [ ] Auto-organização de knowledge base
- [ ] Detecção de gaps de conhecimento
- [ ] Sugestões de estudo personalizadas

---

## ⚙️ Configuração Avançada

### Ajustar Parâmetros

```python
# No código: darwin/backend/kec_unified_api/app/services/continuous_learning.py

learning_engine = ContinuousLearningEngine(
    semantic_memory_service,
    min_interactions_for_training=50,   # Mínimo para treinar
    retrain_interval_hours=24,          # Frequência de re-treino
)
```

**Recomendações**:
- **Uso intenso** (10+ interações/dia): `retrain_interval_hours=12`
- **Uso moderado** (5-10/dia): `retrain_interval_hours=24`
- **Uso leve** (<5/dia): `retrain_interval_hours=48`

---

## 🚨 Troubleshooting

### Sistema não aprende

**Verificar**:
```bash
# 1. Quantas interações registradas?
curl http://localhost:8090/api/v1/memory/profile | jq '.total_interactions'

# Se < 50: ainda não treinou, normal!
```

### Sugestões irrelevantes

**Solução**:
```bash
# 1. Dar feedback negativo
curl -X POST http://localhost:8090/api/v1/memory/feedback \
  -d '{"query": "...", "result_position": 0, "helpful": false}'

# 2. Aguardar próximo re-treino (24h)
```

### Busca não personalizada

**Verificar logs**:
```bash
tail -f darwin/backend/kec_unified_api/logs/app.log | grep "Continuous learning"
```

Se vir warnings: sistema pulou personalização (não falha silenciosamente)

---

## 🎉 Conclusão

Agora DARWIN é sua **extensão neural digital**:

✅ Aprende com VOCÊ continuamente  
✅ Antecipa suas necessidades  
✅ Personaliza tudo para seu perfil único  
✅ Conecta conhecimentos como VOCÊ faz  
✅ Evolui junto com você ao longo do tempo  

**Use bastante e veja DARWIN virar parte do seu processo de pensamento!** 🧠🚀

