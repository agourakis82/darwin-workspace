# Guia do Usuário - KEC 2.0 (Curvatura, Entropia, Coerência)

Este guia explica como usar o sistema KEC 2.0 do DARWIN para análise de scaffolds biomédicos.

## Índice

1. [Introdução](#introdução)
2. [Conceitos Fundamentais](#conceitos-fundamentais)
3. [Workflow de Análise](#workflow-de-análise)
4. [Interpretação de Resultados](#interpretação-de-resultados)
5. [Exemplos Práticos](#exemplos-práticos)
6. [Referências Científicas](#referências-científicas)

---

## Introdução

KEC 2.0 é um framework científico rigoroso para análise de microarquitetura de scaffolds porosos, baseado em métricas de teoria de redes:

- **K** (Curvatura): Identifica gargalos estruturais
- **E** (Entropia): Quantifica a diversidade de caminhos
- **C** (Coerência): Avalia a integração global da rede

**Referência**: Agourakis, D.C. (2025). "Análise da Microarquitetura de Scaffolds Porosos via Métricas de Rede (Entropia, Curvatura e Coerência) como Preditores de Desempenho em Engenharia Tecidual"

---

## Conceitos Fundamentais

### Entropia (H)

**O que é**: Mede a aleatoriedade e diversidade de caminhos disponíveis na rede de poros.

**Como é calculado**: Entropia espectral do Laplaciano normalizado do grafo.

**Valores típicos**:
- H < 0.5: Baixa entropia, possíveis gargalos
- H = 0.5-1.0: Entropia moderada
- H > 1.0: Alta entropia, bem conectado ✅

**Interpretação biológica**: Alta entropia correlaciona com melhor infiltração celular, pois células encontram múltiplas rotas para contornar obstáculos.

### Curvatura (κ)

**O que é**: Identifica arestas críticas (gargalos) vs redundantes na rede.

**Como é calculado**:
- **Forman**: Curvatura 2-complex, baseada em graus e triângulos
- **Ollivier-Ricci**: Baseada em transporte ótimo entre vizinhanças (computacionalmente intenso)

**Valores típicos**:
- κ < 0: Gargalo (ponte crítica)
- κ ≈ 0: Conexão normal
- κ > 0: Redundância (múltiplos caminhos)

**Interpretação**:
- Fração de arestas negativas < 10%: Scaffold bem projetado ✅
- Fração > 30%: Muitos gargalos, vascularização prejudicada ❌

### Coerência (σ, φ)

**O que é**: Avalia se o scaffold se comporta como uma rede integrada (small-world).

**Como é calculado**:
- **σ (Small-World Index)**: (C/C_rand) / (L/L_rand)
- **φ (Small-World Propensity)**: Escore normalizado 0-1

**Valores típicos**:
- σ < 1: Não é small-world
- σ = 1-2: Small-world fraco
- σ > 2: Small-world claro ✅
- φ > 0.8: Coerência excelente ✅

**Interpretação biológica**: Alta coerência correlaciona com preenchimento tecidual uniforme.

### Diâmetro de Percolação (d_perc)

**O que é**: Maior tamanho de objeto capaz de atravessar completamente a rede de poros.

**Valores típicos**:
- d_perc > 40 μm: Adequado para regeneração óssea ✅
- d_perc = 20-40 μm: Adequado para cartilagem
- d_perc < 20 μm: Apenas superfície será colonizada ❌

---

## Workflow de Análise

### 1. Preparar Imagem MicroCT

```python
import numpy as np
from scipy import ndimage

# Carregar imagem
image = np.load("scaffold.npy")

# Binarizar se necessário
threshold = 0.5
binary_image = (image > threshold).astype(np.uint8)

# Filtrar ruído (opcional)
binary_image = ndimage.median_filter(binary_image, size=3)

# Salvar processada
np.save("scaffold_binary.npy", binary_image)
```

### 2. Analisar via API

```python
import requests

# Upload e análise
with open("scaffold_binary.npy", "rb") as f:
    response = requests.post(
        "http://localhost:8090/api/v1/kec/microct/process",
        files={"file": f},
        headers={"Authorization": "Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"}
    )

results = response.json()
print(results["kec_metrics"])
```

### 3. Ou Gerar Scaffold Sintético

```python
response = requests.post(
    "http://localhost:8090/api/v1/kec/synthetic",
    json={
        "size": [100, 100, 100],
        "porosity": 0.7,
        "structure_type": "blobs"  # ou "cylinders", "spheres", "lattice"
    },
    headers={"Authorization": "Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"}
)

results = response.json()
```

---

## Interpretação de Resultados

### Exemplo de Resultado

```json
{
  "H_spectral": 1.35,
  "forman_curvature": {
    "mean": 0.05,
    "std": 1.2,
    "negative_fraction": 0.08
  },
  "sigma": 2.7,
  "swp_phi": 0.86,
  "d_perc": 48.5,
  "validation": {
    "overall_quality": "excellent",
    "checks": [
      {"metric": "H_spectral", "value": 1.35, "status": "good"},
      {"metric": "sigma", "value": 2.7, "status": "excellent"},
      {"metric": "swp_phi", "value": 0.86, "status": "excellent"},
      {"metric": "forman_negative_fraction", "value": 0.08, "status": "excellent"},
      {"metric": "d_perc", "value": 48.5, "status": "excellent"}
    ]
  }
}
```

### Avaliação de Qualidade

| Métrica | Valor | Status | Interpretação |
|---------|-------|--------|---------------|
| H_spectral | 1.35 | ✅ Bom | Alta conectividade, múltiplas rotas |
| σ (sigma) | 2.7 | ✅ Excelente | Estrutura small-world clara |
| φ (phi) | 0.86 | ✅ Excelente | Coerência ótima |
| Curvatura negativa | 8% | ✅ Excelente | Poucos gargalos |
| d_perc | 48.5 μm | ✅ Excelente | Adequado para osso |

**Conclusão**: Scaffold excelente para regeneração óssea.

### Critérios por Tecido

#### Osso
- H > 1.0
- σ > 2.0
- φ > 0.7
- d_perc > 40 μm
- Curvatura negativa < 15%

#### Cartilagem
- H > 0.8
- σ > 1.5
- φ > 0.6
- d_perc > 25 μm
- Curvatura negativa < 20%

#### Pele/Tecido Mole
- H > 0.6
- σ > 1.0
- φ > 0.5
- d_perc > 15 μm
- Curvatura negativa < 25%

---

## Exemplos Práticos

### Exemplo 1: Comparar Dois Scaffolds

```python
# Analisar Scaffold A
scaffold_a = requests.post(...).json()
H_a = scaffold_a["kec_metrics"]["H_spectral"]
sigma_a = scaffold_a["kec_metrics"]["sigma"]

# Analisar Scaffold B
scaffold_b = requests.post(...).json()
H_b = scaffold_b["kec_metrics"]["H_spectral"]
sigma_b = scaffold_b["kec_metrics"]["sigma"]

# Comparar
if H_a > H_b and sigma_a > sigma_b:
    print("Scaffold A é superior (maior entropia e coerência)")
elif H_b > H_a and sigma_b > sigma_a:
    print("Scaffold B é superior")
else:
    print("Scaffolds têm trade-offs, análise adicional necessária")
```

### Exemplo 2: Otimização Iterativa

```python
best_quality = 0
best_params = None

for porosity in [0.6, 0.65, 0.7, 0.75, 0.8]:
    response = requests.post(
        "http://localhost:8090/api/v1/kec/synthetic",
        json={
            "size": [100, 100, 100],
            "porosity": porosity,
            "structure_type": "blobs"
        },
        headers={"Authorization": "Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"}
    )
    
    results = response.json()
    quality = results["kec_metrics"]["validation"]["overall_quality"]
    
    if quality == "excellent":
        best_params = {"porosity": porosity}
        break

print(f"Melhor porosidade: {best_params['porosity']}")
```

### Exemplo 3: Exportar Relatório

```python
import json

response = requests.post(...).json()
kec = response["kec_metrics"]

report = f"""
# Relatório de Análise KEC

## Scaffold: {scaffold_id}
Data: {datetime.now().isoformat()}

## Métricas KEC
- Entropia (H): {kec['H_spectral']:.3f} bits
- Small-World Index (σ): {kec['sigma']:.2f}
- Small-World Propensity (φ): {kec['swp_phi']:.3f}
- Diâmetro de Percolação: {kec['d_perc']:.1f} μm
- Curvatura Negativa: {kec['forman_curvature']['negative_fraction']*100:.1f}%

## Avaliação
Qualidade Geral: {kec['validation']['overall_quality'].upper()}

## Recomendação
{"✅ Adequado para testes in vitro" if kec['validation']['overall_quality'] in ['excellent', 'good'] else "❌ Requer otimização"}
"""

with open(f"report_{scaffold_id}.md", "w") as f:
    f.write(report)
```

---

## Referências Científicas

1. **Entropia Espectral**:
   - Von Neumann entropy do Laplaciano normalizado
   - Ref: Teschendorff & Severini (2010). Sci Rep.

2. **Curvatura de Forman**:
   - Curvatura discreta para 2-complexos
   - Ref: Sreejith et al. (2016). J Stat Mech.

3. **Curvatura de Ollivier-Ricci**:
   - Baseada em transporte ótimo
   - Ref: Ni et al. (2019). Sci Rep.

4. **Small-Worldness**:
   - Índice σ: Humphries & Gurney (2008)
   - Propensão φ: Muldoon et al. (2016). Sci Rep.

5. **Percolação**:
   - Ashworth et al. (2015). Acta Biomaterialia.
   - Palmroth et al. (2020). J R Soc Interface.

6. **Aplicação em Scaffolds**:
   - Mukasheva et al. (2024). Front Bioeng Biotechnol.
   - Wang et al. (2021). Sci Rep.

---

## Suporte

Para mais informações:
- [Documentação da API](API_DOCUMENTATION.md)
- [Paper KEC 2.0](KEC_2.0_IMPLEMENTATION_PLAN.md)
- [Exemplos de Código](../tests/quick_kec_test.py)



