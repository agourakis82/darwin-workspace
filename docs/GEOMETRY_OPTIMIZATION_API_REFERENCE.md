# API Reference - Sistema de Otimização de Geometrias

## Visão Geral

Esta documentação descreve a API REST e WebSocket do Sistema de Otimização de Geometrias. A API permite otimização de scaffolds biomédicos, geração de geometrias 3D, processamento em batch e validação com dados da literatura.

**Base URL**: `http://localhost:8000/api/optimization`

## Autenticação

A API usa autenticação baseada em tokens JWT:

```http
Authorization: Bearer <your_jwt_token>
```

## Endpoints REST

### 1. Otimização de Geometria

#### POST /optimization/geometry

Otimiza parâmetros KEC de uma geometria inicial.

**Request Body**:
```json
{
  "initial_geometry": "base64_encoded_geometry_data",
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
    },
    {
      "name": "pore_size",
      "constraint_type": "bound",
      "lower_bound": 100.0,
      "upper_bound": 500.0
    }
  ],
  "objectives": [
    {
      "name": "curvature_error",
      "target_value": 0.0,
      "weight": 1.0,
      "minimize": true
    },
    {
      "name": "entropy_error",
      "target_value": 0.0,
      "weight": 1.0,
      "minimize": true
    },
    {
      "name": "coherence_error",
      "target_value": 0.0,
      "weight": 1.0,
      "minimize": true
    }
  ],
  "algorithm": "nsga2",
  "max_iterations": 50,
  "population_size": 20,
  "convergence_tolerance": 1e-3
}
```

**Response**:
```json
{
  "success": true,
  "job_id": "opt_123456789",
  "status": "completed",
  "result": {
    "optimal_parameters": {
      "mean_curvature_um": 0.0098,
      "structural_entropy": 4.02,
      "structural_coherence": 0.81
    },
    "objective_values": {
      "curvature_error": 0.02,
      "entropy_error": 0.05,
      "coherence_error": 0.01
    },
    "iterations": 45,
    "execution_time": 12.5,
    "convergence_history": [
      {
        "iteration": 0,
        "total_error": 0.5,
        "curvature_error": 0.2,
        "entropy_error": 0.2,
        "coherence_error": 0.1
      }
    ],
    "pareto_front": {
      "points": [
        {
          "parameters": {
            "mean_curvature_um": 0.01,
            "structural_entropy": 4.0,
            "structural_coherence": 0.8
          },
          "objectives": {
            "curvature_error": 0.0,
            "entropy_error": 0.0,
            "coherence_error": 0.0
          }
        }
      ]
    }
  },
  "message": "Optimization completed successfully"
}
```

### 2. Geração de Scaffold

#### POST /optimization/generate

Gera um scaffold 3D baseado em parâmetros especificados.

**Request Body**:
```json
{
  "scaffold_type": "tpms",
  "tpms_type": "gyroid",
  "parameters": {
    "dimensions": [64, 64, 64],
    "voxel_size": 10.0,
    "target_porosity": 0.7,
    "pore_size_mean": 200.0,
    "pore_size_std": 50.0,
    "connectivity_target": 0.8,
    "strut_thickness": 50.0,
    "material_type": "PCL"
  }
}
```

**Response**:
```json
{
  "success": true,
  "result": {
    "mesh": {
      "vertices": [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0]],
      "faces": [[0, 1, 2], [1, 2, 3]],
      "normals": [[0.0, 0.0, 1.0], [0.0, 0.0, 1.0]],
      "metadata": {
        "type": "tpms_gyroid",
        "porosity": 0.72,
        "pore_size_mean": 195.0,
        "connectivity": 0.82
      }
    },
    "generation_time": 2.3,
    "mesh_quality": {
      "vertex_count": 12543,
      "face_count": 25186,
      "aspect_ratio": 1.2,
      "skewness": 0.15
    }
  },
  "message": "Scaffold generated successfully"
}
```

### 3. Pipeline Completo

#### POST /optimization/pipeline

Executa o pipeline completo MicroCT → KEC → Otimização → Geração.

**Request Body**:
```json
{
  "microct_data": {
    "sample_id": "sample_001",
    "material_type": "PCL",
    "voxel_size_um": 10.0,
    "image_dimensions": [512, 512, 512],
    "bit_depth": 16,
    "threshold_method": "Otsu",
    "porosity_percent": 75.0,
    "porosity_sd": 2.0,
    "pore_size_mean_um": 200.0,
    "pore_size_sd_um": 50.0,
    "connectivity_percent": 85.0,
    "connectivity_sd": 3.0
  },
  "optimization_config": {
    "algorithm": "nsga2",
    "max_iterations": 50,
    "population_size": 20,
    "convergence_tolerance": 1e-3,
    "target_kec": {
      "mean_curvature_um": 0.01,
      "structural_entropy": 4.0,
      "structural_coherence": 0.8
    }
  },
  "max_iterations": 10
}
```

**Response**:
```json
{
  "success": true,
  "result": {
    "iterations_completed": 8,
    "execution_time": 45.2,
    "optimization_history": [
      {
        "iteration": 0,
        "kec_parameters": {
          "mean_curvature_um": 0.012,
          "structural_entropy": 3.8,
          "structural_coherence": 0.75
        },
        "objective_values": {
          "curvature_error": 0.2,
          "entropy_error": 0.2,
          "coherence_error": 0.05
        }
      }
    ],
    "convergence_metrics": {
      "final_error": 0.05,
      "convergence_rate": 0.95,
      "stability": 0.98
    },
    "final_geometry": {
      "mesh": {
        "vertices": [[0.0, 0.0, 0.0]],
        "faces": [[0, 1, 2]],
        "metadata": {
          "type": "optimized_scaffold",
          "porosity": 0.73,
          "kec_parameters": {
            "mean_curvature_um": 0.0098,
            "structural_entropy": 4.02,
            "structural_coherence": 0.81
          }
        }
      }
    }
  },
  "message": "Pipeline completed successfully"
}
```

### 4. Status do Pipeline

#### GET /optimization/pipeline/{job_id}/status

Obtém o status de um job de pipeline.

**Response**:
```json
{
  "job_id": "pipeline_123456789",
  "status": "running",
  "progress": 0.65,
  "current_iteration": 13,
  "total_iterations": 20,
  "estimated_completion": "2024-01-15T10:30:00Z",
  "metrics": {
    "current_error": 0.08,
    "best_error": 0.05,
    "convergence_rate": 0.92
  }
}
```

### 5. Processamento em Batch

#### POST /optimization/batch

Submete múltiplas otimizações para processamento em batch.

**Request Body**:
```json
{
  "geometries": [
    "base64_encoded_geometry_1",
    "base64_encoded_geometry_2",
    "base64_encoded_geometry_3"
  ],
  "optimization_config": {
    "algorithm": "nsga2",
    "max_iterations": 30,
    "population_size": 15
  },
  "priority": "normal"
}
```

**Response**:
```json
{
  "success": true,
  "batch_id": "batch_123456789",
  "total_jobs": 3,
  "estimated_completion": "2024-01-15T11:00:00Z",
  "message": "Batch submitted successfully"
}
```

#### GET /optimization/batch/{batch_id}/status

Obtém o status de um batch.

**Response**:
```json
{
  "batch_id": "batch_123456789",
  "status": "processing",
  "total_jobs": 3,
  "completed_jobs": 1,
  "failed_jobs": 0,
  "pending_jobs": 2,
  "progress": 0.33,
  "estimated_completion": "2024-01-15T11:00:00Z"
}
```

#### GET /optimization/batch/{batch_id}/results

Obtém os resultados de um batch.

**Response**:
```json
{
  "batch_id": "batch_123456789",
  "status": "completed",
  "total_jobs": 3,
  "completed_jobs": 3,
  "failed_jobs": 0,
  "results": [
    {
      "job_id": "job_1",
      "success": true,
      "result": {
        "optimal_parameters": {
          "mean_curvature_um": 0.0098,
          "structural_entropy": 4.02,
          "structural_coherence": 0.81
        }
      }
    }
  ]
}
```

### 6. Export de Resultados

#### POST /optimization/export

Exporta resultados em diferentes formatos.

**Request Body**:
```json
{
  "results": [
    {
      "job_id": "job_1",
      "optimal_parameters": {
        "mean_curvature_um": 0.0098,
        "structural_entropy": 4.02,
        "structural_coherence": 0.81
      }
    }
  ],
  "format": "csv",
  "include_metadata": true
}
```

**Response**:
```json
{
  "success": true,
  "export_id": "export_123456789",
  "format": "csv",
  "file_size": 1024,
  "download_url": "/api/optimization/export/export_123456789/download",
  "message": "Export completed successfully"
}
```

#### GET /optimization/export/{export_id}/download

Download do arquivo exportado.

**Response**: Arquivo binário

## WebSocket

### Conexão

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/optimization/{job_id}');
```

### Eventos

#### 1. Progress Update

```json
{
  "type": "progress",
  "data": {
    "job_id": "opt_123456789",
    "progress": 0.65,
    "current_iteration": 13,
    "total_iterations": 20,
    "estimated_completion": "2024-01-15T10:30:00Z"
  }
}
```

#### 2. Metrics Update

```json
{
  "type": "metrics",
  "data": {
    "job_id": "opt_123456789",
    "metrics": {
      "current_error": 0.08,
      "best_error": 0.05,
      "convergence_rate": 0.92,
      "pareto_front_size": 15
    }
  }
}
```

#### 3. Geometry Preview

```json
{
  "type": "geometry_preview",
  "data": {
    "job_id": "opt_123456789",
    "preview": {
      "vertices": [[0.0, 0.0, 0.0]],
      "faces": [[0, 1, 2]],
      "metadata": {
        "porosity": 0.72,
        "kec_parameters": {
          "mean_curvature_um": 0.0098,
          "structural_entropy": 4.02,
          "structural_coherence": 0.81
        }
      }
    }
  }
}
```

#### 4. Completion

```json
{
  "type": "completion",
  "data": {
    "job_id": "opt_123456789",
    "status": "completed",
    "result": {
      "optimal_parameters": {
        "mean_curvature_um": 0.0098,
        "structural_entropy": 4.02,
        "structural_coherence": 0.81
      }
    }
  }
}
```

#### 5. Error

```json
{
  "type": "error",
  "data": {
    "job_id": "opt_123456789",
    "error": "Optimization failed to converge",
    "details": "Maximum iterations reached without convergence"
  }
}
```

## Códigos de Status HTTP

- **200 OK**: Sucesso
- **201 Created**: Recurso criado com sucesso
- **400 Bad Request**: Dados de entrada inválidos
- **401 Unauthorized**: Token de autenticação inválido
- **403 Forbidden**: Acesso negado
- **404 Not Found**: Recurso não encontrado
- **422 Unprocessable Entity**: Dados de entrada válidos mas não processáveis
- **500 Internal Server Error**: Erro interno do servidor
- **503 Service Unavailable**: Serviço temporariamente indisponível

## Limites e Rate Limiting

- **Rate Limit**: 100 requests por minuto por IP
- **Tamanho máximo de geometria**: 100MB
- **Tempo máximo de otimização**: 1 hora
- **Número máximo de jobs em batch**: 50

## Exemplos de Uso

### JavaScript/Node.js

```javascript
const axios = require('axios');

// Otimização de geometria
async function optimizeGeometry(geometry, targetKEC) {
  const response = await axios.post('http://localhost:8000/api/optimization/geometry', {
    initial_geometry: geometry,
    target_kec: targetKEC,
    algorithm: 'nsga2',
    max_iterations: 50
  });
  
  return response.data;
}

// WebSocket para tempo real
const ws = new WebSocket('ws://localhost:8000/ws/optimization/job_123');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Progress:', data.data.progress);
};
```

### Python

```python
import requests
import asyncio
import websockets

# Otimização de geometria
def optimize_geometry(geometry, target_kec):
    response = requests.post(
        'http://localhost:8000/api/optimization/geometry',
        json={
            'initial_geometry': geometry,
            'target_kec': target_kec,
            'algorithm': 'nsga2',
            'max_iterations': 50
        }
    )
    return response.json()

# WebSocket para tempo real
async def listen_to_optimization(job_id):
    uri = f'ws://localhost:8000/ws/optimization/{job_id}'
    async with websockets.connect(uri) as websocket:
        async for message in websocket:
            data = json.loads(message)
            print(f'Progress: {data["data"]["progress"]}')
```

### cURL

```bash
# Otimização de geometria
curl -X POST http://localhost:8000/api/optimization/geometry \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your_token" \
  -d '{
    "initial_geometry": "base64_encoded_geometry",
    "target_kec": {
      "mean_curvature_um": 0.01,
      "structural_entropy": 4.0,
      "structural_coherence": 0.8
    },
    "algorithm": "nsga2",
    "max_iterations": 50
  }'

# Status do pipeline
curl -X GET http://localhost:8000/api/optimization/pipeline/job_123/status \
  -H "Authorization: Bearer your_token"
```

## Changelog da API

### v1.0.0 (2024-01-XX)
- Implementação inicial da API
- Endpoints de otimização e geração
- WebSocket para tempo real

### v1.1.0 (2024-01-XX)
- Adicionado processamento em batch
- Endpoints de export
- Melhorias de performance

### v1.2.0 (2024-01-XX)
- Validação com literatura
- Novos algoritmos de otimização
- Documentação completa
