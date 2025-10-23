# Guia do Usuário - MCP (Model Context Protocol)

Este guia explica como usar o sistema MCP do DARWIN para salvar e recuperar memórias contextuais.

## Índice

1. [Introdução](#introdução)
2. [Casos de Uso](#casos-de-uso)
3. [Como Salvar Memórias](#como-salvar-memórias)
4. [Como Buscar Memórias](#como-buscar-memórias)
5. [Domínios e Tags](#domínios-e-tags)
6. [Integração com Custom GPT](#integração-com-custom-gpt)
7. [Integração com Cursor](#integração-com-cursor)
8. [Melhores Práticas](#melhores-práticas)

---

## Introdução

O MCP (Model Context Protocol) é um sistema de memória semântica que permite armazenar e recuperar informações contextuais importantes. Ele usa ChromaDB para busca vetorial, permitindo encontrar informações relevantes mesmo quando você não se lembra dos termos exatos.

### Benefícios

- **Memória Persistente**: Informações importantes são salvas permanentemente
- **Busca Semântica**: Encontre informações por significado, não apenas por palavras-chave
- **Organização por Domínio**: Organize memórias por área (biomaterials, chemistry, etc)
- **Tags**: Use tags para categorização adicional
- **Integração Multi-plataforma**: Funciona com Custom GPT, Cursor, scripts Python, etc

---

## Casos de Uso

1. **Checkpoints de Projeto**: Salve marcos importantes do desenvolvimento
2. **Soluções de Problemas**: Documente problemas e suas soluções
3. **Configurações**: Armazene configurações complexas
4. **Conhecimento Técnico**: Salve insights e descobertas científicas
5. **Contexto de Conversas**: Mantenha histórico de interações importantes

---

## Como Salvar Memórias

### Via Custom GPT

Simplesmente peça ao Custom GPT para salvar algo:

```
"Salve isso no DARWIN: [sua informação]"
```

### Via Script Python

```python
import requests

response = requests.post(
    "http://localhost:8090/darwinSaveMemory",
    json={
        "title": "Configuração do Experimento X",
        "content": """
        Parâmetros do experimento:
        - Porosidade: 70%
        - Tamanho: 100x100x100
        - Estrutura: Gyroid TPMS
        - KEC Target: H>1.2, σ>2.5, φ>0.85
        """,
        "domain": "biomaterials",
        "tags": ["experimento", "configuração", "kec"],
        "platform": "python"
    }
)
print(response.json())
```

### Via cURL

```bash
curl -X POST http://localhost:8090/darwinSaveMemory \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Solução para Problema Y",
    "content": "O problema X foi resolvido usando...",
    "domain": "backend",
    "tags": ["solução", "bug-fix"],
    "platform": "terminal"
  }'
```

---

## Como Buscar Memórias

### Via Custom GPT

Simplesmente pergunte:

```
"Busque no DARWIN informações sobre KEC scaffolds"
```

### Via Script Python

```python
import requests

response = requests.post(
    "http://localhost:8090/darwinSearchMemory",
    json={
        "query": "configuração experimento scaffold",
        "domain": "biomaterials",  # Opcional
        "limit": 5
    }
)

memories = response.json()["memories"]
for mem in memories:
    print(f"{mem['title']} - Relevância: {1 - mem['distance']:.2%}")
    print(f"Conteúdo: {mem['content'][:200]}...")
    print()
```

### Via cURL

```bash
curl -X POST http://localhost:8090/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{"query":"problemas backend FastAPI","limit":3}'
```

---

## Domínios e Tags

### Domínios Recomendados

- `biomaterials`: Pesquisa em biomateriais e scaffolds
- `chemistry`: Química, ADMET, síntese
- `physics`: Física, mecânica, termodinâmica
- `medicine`: Medicina, diagnóstico, tratamento
- `backend`: Desenvolvimento de software backend
- `frontend`: Desenvolvimento de software frontend
- `testing`: Testes e validação
- `documentation`: Documentação
- `planning`: Planejamento e roadmaps
- `checkpoint`: Checkpoints e marcos
- `research`: Pesquisa científica geral

### Tags Úteis

- Tipo: `experimento`, `configuração`, `solução`, `problema`, `insight`
- Tecnologia: `kec`, `pbpk`, `gnn`, `fastapi`, `react`
- Status: `completo`, `pendente`, `em-progresso`
- Prioridade: `alta`, `média`, `baixa`
- Área: `microct`, `validação`, `otimização`

---

## Integração com Custom GPT

### Configuração

O Custom GPT usa automaticamente os endpoints `/darwinSaveMemory` e `/darwinSearchMemory`.

### Comandos

1. **Salvar**:
   - "Salve isso no DARWIN"
   - "Memorize isso"
   - "Adicione ao contexto"

2. **Buscar**:
   - "Busque no DARWIN informações sobre X"
   - "O que você sabe sobre Y?"
   - "Recupere memórias sobre Z"

---

## Integração com Cursor

### Configuração

1. Verifique o arquivo `.cursor/mcp.json`
2. Reinicie o Cursor
3. O Cursor salvará automaticamente contextos importantes

### Uso

O Cursor salva automaticamente:
- Soluções de problemas
- Configurações importantes
- Padrões de código
- Decisões de arquitetura

---

## Melhores Práticas

### 1. Títulos Descritivos

❌ Ruim: "Teste 1"  
✅ Bom: "Configuração do Experimento de Percolação - Scaffold Gyroid"

### 2. Conteúdo Estruturado

Use markdown para estruturar o conteúdo:

```markdown
# Título Principal

## Seção 1
- Item 1
- Item 2

## Resultados
- Resultado A: 85%
- Resultado B: 92%
```

### 3. Tags Consistentes

Use sempre as mesmas tags para facilitar a busca:
- ✅ Consistente: `kec`, `scaffold`, `experimento`
- ❌ Inconsistente: `KEC`, `Scaffolds`, `exp`, `experimento`

### 4. Domínios Apropriados

Escolha o domínio mais específico possível:
- Para KEC: use `biomaterials`
- Para PBPK: use `medicine` ou `chemistry`
- Para bugs de código: use `backend` ou `frontend`

### 5. Busca Eficaz

- Use termos descritivos: "configuração experimento scaffold gyroid"
- Não use apenas palavras-chave: "config"
- Seja específico sobre o que procura

---

## Exemplos Práticos

### Exemplo 1: Salvar Resultado de Experimento

```python
requests.post("http://localhost:8090/darwinSaveMemory", json={
    "title": "Experimento #42 - Otimização de Scaffold para Osso",
    "content": """
    # Experimento #42
    
    ## Objetivo
    Otimizar scaffold para regeneração óssea usando KEC
    
    ## Parâmetros
    - Estrutura: Gyroid TPMS
    - Porosidade: 75%
    - Dimensões: 10x10x10 mm
    
    ## Resultados KEC
    - H (Entropia): 1.45 bits
    - σ (Small-world): 2.8
    - φ (SWP): 0.87
    - d_perc: 52 μm
    
    ## Conclusão
    Scaffold atende todos os critérios para osso. Prosseguir para testes in vitro.
    """,
    "domain": "biomaterials",
    "tags": ["experimento", "kec", "otimização", "osso", "sucesso"],
    "platform": "lab_notebook"
})
```

### Exemplo 2: Buscar Experimentos Similares

```python
response = requests.post("http://localhost:8090/darwinSearchMemory", json={
    "query": "experimentos scaffold osso com alta entropia",
    "domain": "biomaterials",
    "limit": 3
})

for mem in response.json()["memories"]:
    print(f"Encontrado: {mem['title']}")
    print(f"Relevância: {(1 - mem['distance']) * 100:.1f}%")
```

---

## Limites e Considerações

- **Tamanho do Conteúdo**: Recomendado até 10KB por memória
- **Rate Limiting**: Nenhum atualmente, mas use com moderação
- **Privacidade**: Dados armazenados localmente no ChromaDB
- **Persistência**: Memórias permanecem até serem deletadas manualmente

---

## Próximos Passos

Depois de dominar o básico:
1. Explore busca semântica avançada
2. Use filtros por domínio para refinar buscas
3. Integre com seus próprios scripts e workflows
4. Configure alertas para memórias importantes

---

Para mais informações, consulte a [Documentação da API](API_DOCUMENTATION.md).



