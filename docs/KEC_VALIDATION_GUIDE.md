# Guia de Validação KEC - Curvatura, Entropia e Coerência

## Visão Geral

O sistema de validação KEC (Curvatura, Entropia e Coerência) foi desenvolvido para validar rigorosamente a caracterização de scaffolds biomédicos usando parâmetros fundamentais que descrevem a estrutura e propriedades dos materiais.

### KEC = Curvatura, Entropia e Coerência

- **Curvatura**: Análise de curvatura local e global dos poros e estruturas
- **Entropia**: Medição da complexidade e desordem estrutural  
- **Coerência**: Avaliação da consistência e homogeneidade estrutural

## Módulos de Validação

### 1. Validação de MicroCT (`microct_validation.py`)

**Propósito**: Validar análise de microCT para caracterização de scaffolds biomédicos

**Parâmetros KEC Validados**:
- **Curvatura**: Curvatura média, curvatura gaussiana, anisotropia da curvatura
- **Entropia**: Entropia estrutural, entropia dos poros, entropia de conectividade, uniformidade da entropia
- **Coerência**: Coerência estrutural, coerência dos poros, coerência espacial, consistência da coerência

**Critérios de Validação**:
- Porosidade RMSE < 5%
- R² > 0.95 vs métodos de referência
- Conectividade accuracy > 90%
- Tortuosidade correlation > 0.90
- Reprodutibilidade CV < 5%

**Uso**:
```python
from app.validation.microct_validation import get_microct_validator, MicroCTData

validator = get_microct_validator()
test_data = MicroCTData(
    sample_id="PCL_001",
    material_type="PCL",
    # ... parâmetros KEC
    mean_curvature_um=0.013,
    structural_entropy=4.3,
    structural_coherence=0.83
)
result = validator.validate_complete_analysis("pcl_scaffold_001", test_data)
```

### 2. Validação de Scaffolds KEC (`kec_scaffolds_validation.py`)

**Propósito**: Validar propriedades específicas de scaffolds KEC

**Parâmetros Validados**:
- **Propriedades Mecânicas**: Módulo de Young, resistência à compressão, resistência à tração
- **Degradação**: Taxa de degradação, perda de massa, retenção de peso molecular
- **Biocompatibilidade**: Viabilidade celular, adesão celular, proliferação, resposta inflamatória
- **Permeabilidade**: Permeabilidade à água, oxigênio, difusão de nutrientes
- **Angiogênese**: Score de angiogênese, densidade de vasos, diâmetro de vasos

**Critérios de Validação**:
- Propriedades mecânicas RMSE < 10%
- Degradação R² > 0.90
- Biocompatibilidade accuracy > 85%
- Permeabilidade correlation > 0.85
- KEC consistency > 90%

**Uso**:
```python
from app.validation.kec_scaffolds_validation import get_kec_scaffold_validator, KECScaffoldData

validator = get_kec_scaffold_validator()
test_data = KECScaffoldData(
    sample_id="PCL_KEC_001",
    material_type="PCL",
    # KEC Parameters
    mean_curvature_um=0.013,
    structural_entropy=4.3,
    structural_coherence=0.83,
    # ... outras propriedades
)
result = validator.validate_complete_kec_scaffold("pcl_kec_001", test_data)
```

### 3. Validação CFD (`cfd_scaffolds_validation.py`)

**Propósito**: Validar simulações CFD para fluxo de fluidos em scaffolds

**Parâmetros Validados**:
- **Fluxo de Fluidos**: Perfis de velocidade, gradientes de pressão
- **Transporte de Massa**: Coeficiente de difusão, coeficiente de transferência de massa
- **Permeabilidade**: Permeabilidade, permeabilidade de Darcy, constante de Kozeny-Carman
- **Tortuosidade**: Fator de tortuosidade, difusividade efetiva
- **Correlação KEC**: Correlação entre parâmetros KEC e resultados CFD

**Critérios de Validação**:
- Perfis de velocidade RMSE < 5%
- Gradientes de pressão RMSE < 5%
- Transporte de massa correlation > 0.90
- Permeabilidade correlation > 0.85
- Correlação KEC accuracy > 80%

**Uso**:
```python
from app.validation.cfd_scaffolds_validation import get_cfd_scaffold_validator, CFDSimulationData

validator = get_cfd_scaffold_validator()
test_data = CFDSimulationData(
    simulation_id="PCL_CFD_001",
    scaffold_id="PCL_001",
    material_type="PCL",
    # ... parâmetros de simulação
    curvature_flow_correlation=0.79,
    entropy_flow_correlation=0.83,
    coherence_flow_correlation=0.76
)
result = validator.validate_complete_cfd_simulation("pcl_cfd_001", test_data)
```

### 4. Validação PBPK (`pbpk_scaffolds_validation.py`)

**Propósito**: Validar modelagem PBPK para liberação e distribuição de fármacos em scaffolds

**Parâmetros Validados**:
- **Liberação de Fármacos**: Liberação cumulativa, taxa de liberação
- **Distribuição**: Concentração de fármaco, profundidade de distribuição
- **Clearance**: Taxa de clearance, meia-vida, biodisponibilidade
- **Interações Fármaco-Scaffold**: Afinidade de ligação, capacidade de ligação, energia de interação
- **Correlação KEC**: Correlação entre parâmetros KEC e liberação de fármacos

**Critérios de Validação**:
- Liberação de fármacos R² > 0.90
- Distribuição RMSE < 15%
- Clearance correlation > 0.85
- Correlação KEC accuracy > 80%
- Model fit R² > 0.85

**Uso**:
```python
from app.validation.pbpk_scaffolds_validation import get_pbpk_scaffold_validator, PBPKScaffoldData

validator = get_pbpk_scaffold_validator()
test_data = PBPKScaffoldData(
    simulation_id="PCL_Vancomycin_001",
    scaffold_id="PCL_001",
    drug_id="Vancomycin",
    # ... parâmetros de fármaco e scaffold
    curvature_release_correlation=0.79,
    entropy_release_correlation=0.83,
    coherence_release_correlation=0.76
)
result = validator.validate_complete_pbpk_scaffold("pcl_vancomycin_001", test_data)
```

## Módulos de Suporte

### 5. Métricas Estatísticas (`statistical_metrics.py`)

**Funcionalidades**:
- Cálculo de métricas básicas (média, desvio padrão, mediana)
- Métricas de erro (RMSE, MAE, bias, erro relativo)
- Métricas de correlação (Pearson, Spearman, R²)
- Significância estatística (p-value, intervalo de confiança, effect size)
- Análise de poder estatístico

### 6. Benchmarks de Simuladores (`simulator_benchmarks.py`)

**Funcionalidades**:
- Critérios de benchmark para diferentes tipos de validação
- Datasets de referência para validação
- Validação contra benchmarks estabelecidos
- Métricas de qualidade e performance

### 7. Análise de Sensibilidade (`sensitivity_analysis.py`)

**Funcionalidades**:
- Análise de sensibilidade de parâmetros
- Quantificação de incerteza
- Testes de robustez
- Cálculo de índices de sensibilidade
- Identificação de parâmetros críticos

## Executando Testes

### Teste Simples
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
python test_kec_simple.py
```

### Teste Completo
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
python test_kec_validation.py
```

## Estrutura de Dados

### MicroCTData
```python
@dataclass
class MicroCTData:
    sample_id: str
    material_type: str
    voxel_size_um: float
    image_dimensions: Tuple[int, int, int]
    bit_depth: int
    threshold_method: str
    
    # KEC Parameters
    mean_curvature_um: float
    gaussian_curvature_um2: float
    curvature_anisotropy: float
    structural_entropy: float
    pore_entropy: float
    connectivity_entropy: float
    entropy_uniformity: float
    structural_coherence: float
    pore_coherence: float
    spatial_coherence: float
    coherence_consistency: float
    
    # ... outros parâmetros
```

### KECScaffoldData
```python
@dataclass
class KECScaffoldData:
    sample_id: str
    material_type: str
    
    # KEC Parameters
    mean_curvature_um: float
    gaussian_curvature_um2: float
    curvature_anisotropy: float
    structural_entropy: float
    pore_entropy: float
    connectivity_entropy: float
    entropy_uniformity: float
    structural_coherence: float
    pore_coherence: float
    spatial_coherence: float
    coherence_consistency: float
    
    # Mechanical Properties
    youngs_modulus_mpa: Optional[float]
    compressive_strength_mpa: Optional[float]
    # ... outras propriedades
```

## Critérios de Validação Q1

### Padrões de Nature/Science
- **Rigor Estatístico**: R² > 0.90, RMSE < 10%, p-value < 0.05
- **Reprodutibilidade**: CV < 5% entre diferentes análises
- **Validação Cruzada**: Comparação com métodos de referência
- **Análise de Sensibilidade**: Identificação de parâmetros críticos
- **Documentação Completa**: Metodologia, critérios, limitações

### Benchmarks de Referência
- **MicroCT**: Comparação com porosimetria de mercúrio, método de Arquimedes
- **Scaffolds**: Comparação com testes mecânicos padrão, biocompatibilidade in vitro
- **CFD**: Comparação com simulações OpenFOAM/ANSYS, dados experimentais
- **PBPK**: Comparação com dados de liberação in vitro, estudos clínicos

## Integração com o Sistema

### Backend
Os módulos de validação KEC estão integrados ao backend FastAPI:
- Endpoints de validação disponíveis via API REST
- Integração com sistema de plugins
- Suporte a validação em lote
- Relatórios de validação em JSON

### Frontend
Interface web para:
- Upload de dados de validação
- Visualização de resultados
- Configuração de critérios de validação
- Relatórios interativos

## Próximos Passos

1. **Integração com Datasets Públicos**: Conectar com HuggingFace, Zenodo, OSF
2. **Validação Experimental**: Comparar com dados experimentais reais
3. **Machine Learning**: Implementar modelos preditivos baseados em KEC
4. **Publicação Científica**: Preparar dados para publicação em journals Q1
5. **Expansão de Domínios**: Aplicar validação KEC a outros tipos de biomateriais

## Suporte e Contato

Para dúvidas sobre a validação KEC:
- Documentação técnica: `docs/TECHNICAL_DOCUMENTATION.md`
- Exemplos de uso: `test_kec_simple.py`
- Issues e bugs: GitHub Issues
- Desenvolvimento: Equipe KEC

---

**Nota**: Este sistema de validação KEC foi desenvolvido seguindo padrões rigorosos de validação científica, adequados para publicação em journals de alto impacto como Nature Materials, Biomaterials, e Acta Biomaterialia.
