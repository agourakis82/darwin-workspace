# Guia do Usuário - Sistema de Otimização de Geometrias

## Visão Geral

O Sistema de Otimização de Geometrias é uma ferramenta avançada para otimização de scaffolds biomédicos baseada em parâmetros KEC (Curvatura, Entropia, Coerência). O sistema integra análise MicroCT, otimização multi-objetivo e geração de geometrias 3D para criar scaffolds otimizados para aplicações biomédicas.

## Características Principais

- **Otimização Multi-objetivo**: NSGA-II, MOEA/D, Bayesian Optimization
- **Geração de Geometrias**: TPMS (Gyroid, Diamond, Primitive), Voronoi, Lattice
- **Modificação de Malhas**: Suavização, remeshing, operações morfológicas
- **Pipeline Automático**: Workflow completo MicroCT → KEC → Otimização → Geração
- **Processamento em Batch**: Múltiplas otimizações simultâneas
- **Validação com Literatura**: Comparação com dados científicos validados
- **Interface Web**: Dashboard interativo com visualização 3D

## Instalação e Configuração

### Pré-requisitos

- Python 3.8+
- Node.js 16+
- Docker (opcional)
- 8GB+ RAM recomendado

### Instalação

```bash
# Clone o repositório
git clone <repository-url>
cd kec-biomaterials-scaffolds

# Instalar dependências Python
pip install -r requirements.txt

# Instalar dependências Node.js
cd darwin/frontend/ui
npm install

# Voltar ao diretório raiz
cd ../../..
```

### Configuração

1. **Configurar variáveis de ambiente**:
```bash
cp .env.example .env
# Editar .env com suas configurações
```

2. **Inicializar banco de dados**:
```bash
python -m alembic upgrade head
```

3. **Iniciar serviços**:
```bash
# Backend
cd darwin/backend/kec_unified_api
uvicorn app.main:app --reload

# Frontend (em outro terminal)
cd darwin/frontend/ui
npm run dev
```

## Uso Básico

### 1. Acessar o Dashboard

Abra seu navegador e acesse: `http://localhost:3000/optimization`

### 2. Configurar Parâmetros de Otimização

#### Parâmetros KEC Alvo
- **Curvatura Média**: 0.001 - 0.1 μm⁻¹
- **Entropia Estrutural**: 2.0 - 6.0
- **Coerência Estrutural**: 0.5 - 1.0

#### Constraints
- **Porosidade**: 60% - 95%
- **Tamanho de Poros**: 100 - 800 μm
- **Conectividade**: 70% - 100%

#### Algoritmo de Otimização
- **NSGA-II**: Para problemas multi-objetivo
- **MOEA/D**: Para decomposição de objetivos
- **Bayesian**: Para otimização eficiente

### 3. Executar Otimização

1. Clique em "Iniciar Otimização"
2. Acompanhe o progresso em tempo real
3. Visualize a convergência no gráfico
4. Analise o Pareto front

### 4. Analisar Resultados

- **Parâmetros Otimizados**: Valores KEC finais
- **Geometria 3D**: Visualização interativa
- **Métricas de Qualidade**: Porosidade, conectividade, etc.
- **Validação**: Comparação com literatura

## Uso Avançado

### Pipeline Automático

```python
from app.services.kec_optimization_pipeline import KECOptimizationPipeline
from app.services.microct_validation import MicroCTData

# Criar dados MicroCT
microct_data = MicroCTData(
    sample_id="sample_001",
    material_type="PCL",
    voxel_size_um=10.0,
    porosity_percent=75.0,
    mean_curvature_um=0.01,
    structural_entropy=4.0,
    structural_coherence=0.8
)

# Configurar otimização
config = OptimizationConfig(
    algorithm="nsga2",
    max_iterations=50,
    population_size=20
)

# Executar pipeline
pipeline = KECOptimizationPipeline()
result = await pipeline.run_full_pipeline(
    microct_data=microct_data,
    optimization_config=config
)
```

### Processamento em Batch

```python
from app.services.batch_processor import BatchProcessor

# Criar múltiplas geometrias
geometries = [generate_geometry() for _ in range(10)]

# Submeter batch
processor = BatchProcessor()
batch_id = await processor.submit_batch(
    geometries=geometries,
    optimization_config=config,
    priority=JobPriority.HIGH
)

# Aguardar resultados
results = await processor.get_batch_results(batch_id)
```

### Geração de Geometrias

```python
from app.services.scaffold_generator import ScaffoldGenerator

generator = ScaffoldGenerator()

# Gerar scaffold TPMS
params = ScaffoldParameters(
    dimensions=(64, 64, 64),
    voxel_size=10.0,
    target_porosity=0.7
)

result = await generator.generate_tpms("gyroid", params)
```

### Modificação de Malhas

```python
from app.services.mesh_modifier import MeshModifier

modifier = MeshModifier()

# Suavizar malha
result = await modifier.smooth_mesh(
    mesh=mesh,
    method="laplacian",
    iterations=3
)

# Remeshing adaptativo
result = await modifier.adaptive_remesh(
    mesh=mesh,
    target_edge_length=0.5,
    quality_threshold=0.1
)
```

## API REST

### Endpoints Principais

#### Otimização de Geometria
```http
POST /api/optimization/geometry
Content-Type: application/json

{
  "initial_geometry": "base64_encoded_geometry",
  "target_kec": {
    "mean_curvature_um": 0.01,
    "structural_entropy": 4.0,
    "structural_coherence": 0.8
  },
  "constraints": [
    {
      "name": "porosity",
      "constraint_type": "bound",
      "lower_bound": 0.6,
      "upper_bound": 0.9
    }
  ],
  "objectives": [
    {
      "name": "curvature_error",
      "target_value": 0.0,
      "weight": 1.0,
      "minimize": true
    }
  ]
}
```

#### Geração de Scaffold
```http
POST /api/optimization/generate
Content-Type: application/json

{
  "scaffold_type": "tpms",
  "parameters": {
    "dimensions": [64, 64, 64],
    "voxel_size": 10.0,
    "target_porosity": 0.7,
    "pore_size_mean": 200.0
  }
}
```

#### Pipeline Completo
```http
POST /api/optimization/pipeline
Content-Type: application/json

{
  "microct_data": {
    "sample_id": "sample_001",
    "material_type": "PCL",
    "porosity_percent": 75.0,
    "mean_curvature_um": 0.01
  },
  "optimization_config": {
    "algorithm": "nsga2",
    "max_iterations": 50
  }
}
```

### WebSocket para Tempo Real

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/optimization/job_123');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Progress:', data.progress);
  console.log('Metrics:', data.metrics);
  console.log('Geometry Preview:', data.geometry_preview);
};
```

## Validação e Qualidade

### Validação com Literatura

O sistema inclui validação automática contra dados da literatura científica:

- **PCL Scaffolds**: Karageorgiou & Kaplan (2005)
- **PLA Scaffolds**: Hutmacher (2000)
- **Collagen-GAG**: Yannas et al. (1989)

### Métricas de Qualidade

- **Porosidade**: 60-95% (dependendo do material)
- **Tamanho de Poros**: 100-800 μm
- **Conectividade**: 70-100%
- **Propriedades Mecânicas**: Módulo de compressão, resistência
- **Propriedades Biológicas**: Viabilidade celular, proliferação

### Validação Estatística

- **Significância Estatística**: Teste t, ANOVA
- **Análise de Convergência**: Histórico de otimização
- **Validação Cruzada**: Comparação com datasets externos

## Troubleshooting

### Problemas Comuns

#### 1. Otimização Não Converge
- **Causa**: Parâmetros muito restritivos
- **Solução**: Aumentar tolerância de convergência ou relaxar constraints

#### 2. Geometria Inválida
- **Causa**: Parâmetros KEC fora do range
- **Solução**: Verificar valores alvo e constraints

#### 3. Performance Lenta
- **Causa**: Geometrias muito grandes ou muitas iterações
- **Solução**: Reduzir dimensões ou usar processamento em batch

#### 4. Erro de Memória
- **Causa**: Geometrias muito grandes
- **Solução**: Reduzir dimensões ou usar processamento incremental

### Logs e Debugging

```bash
# Ver logs do backend
tail -f logs/optimization.log

# Ver logs do frontend
cd darwin/frontend/ui
npm run dev -- --verbose

# Ver logs do Docker
docker-compose logs -f
```

### Configuração de Performance

```python
# Configurações de performance
OPTIMIZATION_CONFIG = {
    "max_workers": 4,  # Número de workers paralelos
    "memory_limit": "8GB",  # Limite de memória
    "cache_size": 1000,  # Tamanho do cache
    "batch_size": 10  # Tamanho do batch
}
```

## Exemplos Práticos

### Exemplo 1: Otimização de Scaffold PCL

```python
# Configurar otimização para PCL
config = OptimizationConfig(
    algorithm="nsga2",
    max_iterations=50,
    population_size=20,
    target_kec={
        "mean_curvature_um": 0.01,  # Baseado em literatura
        "structural_entropy": 4.0,
        "structural_coherence": 0.8
    }
)

# Executar otimização
result = await optimizer.optimize_kec_parameters(
    initial_geometry=geometry,
    target_kec=config.target_kec,
    constraints=config.constraints,
    objectives=config.objectives
)

# Validar resultados
validation = await validator.validate_against_literature(
    material_type="PCL",
    kec_params=result.optimal_parameters
)
```

### Exemplo 2: Geração de Scaffold Gyroid

```python
# Configurar parâmetros
params = ScaffoldParameters(
    dimensions=(64, 64, 64),
    voxel_size=10.0,
    target_porosity=0.7,
    pore_size_mean=200.0,
    material_type="PCL"
)

# Gerar scaffold
generator = ScaffoldGenerator()
result = await generator.generate_tpms("gyroid", params)

# Exportar malha
exporter = ResultsExporter()
await exporter.export_mesh(
    mesh_data=result.mesh,
    format="stl",
    filename="scaffold_gyroid.stl"
)
```

### Exemplo 3: Processamento em Batch

```python
# Criar múltiplas configurações
configs = []
for i in range(10):
    config = OptimizationConfig(
        algorithm="nsga2",
        max_iterations=20,
        target_kec={
            "mean_curvature_um": 0.01 + i * 0.001,
            "structural_entropy": 4.0 + i * 0.1,
            "structural_coherence": 0.8 + i * 0.01
        }
    )
    configs.append(config)

# Submeter batch
processor = BatchProcessor(max_workers=4)
batch_id = await processor.submit_batch(
    geometries=geometries,
    optimization_configs=configs
)

# Aguardar resultados
results = await processor.get_batch_results(batch_id)
```

## Recursos Adicionais

### Documentação Técnica
- [API Reference](API_REFERENCE.md)
- [Arquitetura do Sistema](ARCHITECTURE.md)
- [Guia de Desenvolvimento](DEVELOPMENT_GUIDE.md)

### Exemplos e Tutoriais
- [Tutorial Básico](tutorials/basic_optimization.md)
- [Tutorial Avançado](tutorials/advanced_optimization.md)
- [Exemplos de Código](examples/)

### Suporte
- [FAQ](FAQ.md)
- [Issues](https://github.com/your-repo/issues)
- [Discussions](https://github.com/your-repo/discussions)

## Changelog

### v1.0.0 (2024-01-XX)
- Implementação inicial do sistema
- Otimização multi-objetivo
- Geração de geometrias TPMS
- Interface web básica

### v1.1.0 (2024-01-XX)
- Adicionado processamento em batch
- Validação com literatura
- WebSocket para tempo real
- Export de resultados

### v1.2.0 (2024-01-XX)
- Melhorias de performance
- Novos algoritmos de otimização
- Validação estatística
- Documentação completa
