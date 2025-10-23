# Guia do Usuário - Validação Científica

Este guia explica como usar o sistema de validação científica do DARWIN para análise estatística rigorosa de dados.

## Índice

1. [Introdução](#introdução)
2. [Níveis de Validação](#níveis-de-validação)
3. [Testes Estatísticos Disponíveis](#testes-estatísticos-disponíveis)
4. [Workflow de Validação](#workflow-de-validação)
5. [Exemplos Práticos](#exemplos-práticos)
6. [Interpretação de Resultados](#interpretação-de-resultados)

---

## Introdução

O sistema de validação científica do DARWIN implementa análise estatística rigorosa para publicação científica de alto nível (Q1/Nature).

### Funcionalidades

- ✅ Testes de normalidade e homogeneidade
- ✅ Comparação de médias (t-test, Mann-Whitney, ANOVA, Kruskal-Wallis)
- ✅ Análise de correlação (Pearson, Spearman, Kendall)
- ✅ Tamanho de efeito (Cohen's d, Hedges' g)
- ✅ Poder estatístico automático
- ✅ Intervalos de confiança (95%)
- ✅ Correção para múltiplos testes (Bonferroni, FDR)
- ✅ Suporte para CSV e Excel

---

## Níveis de Validação

### BASIC
- Testes descritivos básicos
- Sem correção para múltiplos testes
- Uso: Análise exploratória inicial

### STANDARD
- Testes inferenciais padrão
- Correção FDR para múltiplos testes
- Uso: Análises intermediárias

### RIGOROUS
- Testes rigorosos
- Correção FDR (Benjamini-Hochberg)
- Tamanho de efeito e poder estatístico
- Uso: Preparação para publicação

### PUBLICATION
- Nível de publicação científica
- Correção FDR (Benjamini-Yekutieli)
- Todos os testes de validação
- Uso: Submissão a periódicos

### Q1_NATURE
- Nível Q1/Nature (máximo rigor)
- Correção Bonferroni (mais conservadora)
- Validação completa com todos os checks
- Uso: Publicações de alto impacto

---

## Testes Estatísticos Disponíveis

### 1. Teste de Normalidade (Shapiro-Wilk)

Verifica se os dados seguem distribuição normal.

**Quando usar**: Antes de aplicar testes paramétricos (t-test, ANOVA)

**Interpretação**:
- p > 0.05: Dados são normais ✅
- p < 0.05: Dados não são normais, use testes não-paramétricos

### 2. Teste de Homogeneidade (Levene)

Verifica se as variâncias dos grupos são homogêneas.

**Quando usar**: Antes de t-test ou ANOVA

**Interpretação**:
- p > 0.05: Variâncias homogêneas ✅
- p < 0.05: Variâncias heterogêneas, use Welch's t-test

### 3. Comparação de Médias

#### t-test de Student
- Dados normais + variâncias homogêneas
- Compara médias de 2 grupos

#### Welch's t-test
- Dados normais + variâncias heterogêneas
- Compara médias de 2 grupos

#### Mann-Whitney U
- Dados não-normais
- Compara distribuições de 2 grupos

#### One-way ANOVA
- Dados normais + variâncias homogêneas
- Compara médias de 3+ grupos

#### Kruskal-Wallis H
- Dados não-normais
- Compara distribuições de 3+ grupos

### 4. Análise de Correlação

#### Pearson's r
- Dados normais
- Correlação linear

#### Spearman's ρ
- Dados não-normais ou relação monotônica
- Correlação de ranks

#### Kendall's τ
- Dados ordinais
- Correlação de concordância

### 5. Tamanho de Efeito

- **Cohen's d**: Diferença padronizada entre médias
  - d < 0.2: Negligível
  - d = 0.2-0.5: Pequeno
  - d = 0.5-0.8: Médio
  - d > 0.8: Grande

- **Hedges' g**: Cohen's d corrigido para amostras pequenas

### 6. Correção para Múltiplos Testes

- **Bonferroni**: Mais conservador, controla FWER
- **FDR (Benjamini-Hochberg)**: Menos conservador, controla FDR
- **FDR (Benjamini-Yekutieli)**: Intermediário, para dependências arbitrárias

---

## Workflow de Validação

### 1. Preparar Dados

```python
import pandas as pd

# Criar dataset
df = pd.DataFrame({
    "group": ["control"] * 10 + ["treatment"] * 10,
    "infiltration_depth": [10, 12, 11, 9, 13, 10, 11, 12, 10, 11,  # control
                          25, 28, 26, 27, 29, 25, 26, 28, 27, 26],  # treatment
    "vascularization": [15, 17, 16, 14, 18, 15, 16, 17, 15, 16,  # control
                       40, 45, 42, 43, 46, 40, 41, 44, 43, 42]   # treatment
})

# Salvar como CSV
df.to_csv("experiment_results.csv", index=False)
```

### 2. Validar via API

```python
import requests

# Validação completa
with open("experiment_results.csv", "rb") as f:
    response = requests.post(
        "http://localhost:8090/api/v1/validation/dataset",
        files={"file": f},
        data={
            "target_column": "infiltration_depth",
            "group_column": "group",
            "level": "publication"
        },
        headers={"Authorization": "Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"}
    )

results = response.json()
```

### 3. Analisar Resultados

```python
# Verificar testes realizados
for test in results["tests"]:
    print(f"Variável: {test['variable']}")
    print(f"Normalidade: {test['normality']}")
    print(f"Homogeneidade: {test['homogeneity']}")
    print(f"Comparação: {test['comparison']}")
    print(f"p-value: {test['comparison']['p_value']}")
    print(f"Cohen's d: {test['comparison']['effect_size']['cohens_d']}")
    print()
```

---

## Exemplos Práticos

### Exemplo 1: Comparar Scaffolds

```python
# Dados
control_infiltration = [10, 12, 11, 9, 13, 10, 11, 12, 10, 11]
treatment_infiltration = [25, 28, 26, 27, 29, 25, 26, 28, 27, 26]

# Criar dataset
df = pd.DataFrame({
    "group": ["control"] * 10 + ["treatment"] * 10,
    "infiltration": control_infiltration + treatment_infiltration
})
df.to_csv("comparison.csv", index=False)

# Validar
with open("comparison.csv", "rb") as f:
    response = requests.post(
        "http://localhost:8090/api/v1/validation/compare",
        files={"file": f},
        data={
            "column": "infiltration",
            "group_column": "group",
            "test_type": "auto"
        },
        headers={"Authorization": "Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"}
    )

result = response.json()
print(f"Teste: {result['test']}")
print(f"p-value: {result['p_value']}")
print(f"Significativo: {result['significant']}")
print(f"Cohen's d: {result['effect_size']['cohens_d']}")
print(f"Interpretação: {result['interpretation']}")
```

**Saída esperada**:
```
Teste: Student's t-test
p-value: 0.0001
Significativo: True
Cohen's d: 4.85
Interpretação: The difference is statistically significant (p=0.0001)
```

### Exemplo 2: Correlação entre KEC e Infiltração

```python
# Dados simulados
df = pd.DataFrame({
    "H_entropy": [0.5, 0.8, 1.0, 1.2, 1.4, 1.6, 0.6, 0.9, 1.1, 1.3],
    "infiltration": [10, 15, 20, 25, 30, 35, 12, 18, 22, 28]
})
df.to_csv("correlation.csv", index=False)

# Analisar correlação
with open("correlation.csv", "rb") as f:
    response = requests.post(
        "http://localhost:8090/api/v1/validation/correlation",
        files={"file": f},
        data={
            "x_column": "H_entropy",
            "y_column": "infiltration",
            "method": "pearson"
        },
        headers={"Authorization": "Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"}
    )

result = response.json()
print(f"Correlação: {result['coefficient']:.3f}")
print(f"p-value: {result['p_value']}")
print(f"Força: {result['strength']}")
print(f"Direção: {result['direction']}")
```

**Saída esperada**:
```
Correlação: 0.985
p-value: 0.0001
Força: near perfect
Direção: positive
```

---

## Interpretação de Resultados

### p-value

- p < 0.001: Evidência muito forte (***)
- p < 0.01: Evidência forte (**)
- p < 0.05: Evidência moderada (*)
- p ≥ 0.05: Sem evidência significativa (ns)

### Tamanho de Efeito

- Pequeno: Diferença detectável, mas de baixa relevância prática
- Médio: Diferença moderada, relevância prática intermediária
- Grande: Diferença substancial, alta relevância prática

### Poder Estatístico

- Power < 0.8: Amostra insuficiente, aumentar n
- Power ≥ 0.8: Amostra adequada ✅
- Power ≥ 0.95: Amostra excelente ✅✅

---

## Melhores Práticas

1. **Sempre verifique pressupostos**:
   - Normalidade antes de t-test/ANOVA
   - Homogeneidade antes de t-test/ANOVA
   - Use testes não-paramétricos se pressupostos violados

2. **Reporte tudo**:
   - p-value
   - Tamanho de efeito
   - Intervalos de confiança
   - Poder estatístico

3. **Corrija para múltiplos testes**:
   - Use FDR para exploração
   - Use Bonferroni para confirmação

4. **Documente decisões**:
   - Por que escolheu cada teste
   - Como tratou outliers
   - Transformações aplicadas

---

Para mais informações, consulte a [Documentação da API](API_DOCUMENTATION.md).



