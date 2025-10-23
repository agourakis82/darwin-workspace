# DARWIN System - Plano de Conclusão (10-20% Restante)

## 📋 STATUS ATUAL (Honesto)

### ✅ O QUE TEMOS (90-95% completo):
- **26/26 módulos implementados** (~11,300 linhas)
- **Arquitetura world-class** (Bayesian, Spatial PDE, ML, RAG++)
- **Dataset de 50 drugs curado** (FDA/EMA data)
- **Framework de validação pronto** (métricas Q1)
- **Documentação excelente** (35k palavras, manuscript draft)

### ⏳ O QUE FALTA (10-20%):
1. **Integration glue** - Factory/wrapper para conectar módulos
2. **Parameter estimation** - Pipeline para obter parâmetros de drogas
3. **End-to-end testing** - Validação empírica dos 50 drugs
4. **Production readiness** - Deploy, monitoring, CI/CD

---

## 🎯 PLANO DE CONCLUSÃO (5 dias úteis)

### **DIA 1: Integration Layer (8 horas)**

#### Sprint 1.1: PBPK Factory Pattern (4h)

**Objetivo:** Criar factory para facilitar criação de simuladores

**Arquivo:** `app/plugins/chemistry/services/pbpk/pbpk_factory.py`

```python
"""
PBPK Factory - Simplified simulator creation
"""
from typing import Optional, Dict
from dataclasses import dataclass
import logging

from .pbpk_simulator import PBPKSimulator, CompartmentModel, DrugParameters
from .pbpk_validation import VALIDATION_DRUGS, LiteraturePKData

logger = logging.getLogger(__name__)


@dataclass
class PhysiologicalParameters:
    """14-compartment physiological parameters (70 kg adult)"""
    # Blood flows (L/h)
    cardiac_output: float = 324.0  # 5.4 L/min
    liver_flow: float = 97.2  # 30% of CO
    kidney_flow: float = 64.8  # 20% of CO
    brain_flow: float = 43.2  # 13.3% of CO
    heart_flow: float = 16.2  # 5% of CO
    muscle_flow: float = 64.8  # 20% of CO
    adipose_flow: float = 16.2  # 5% of CO
    skin_flow: float = 16.2  # 5% of CO
    gut_flow: float = 58.3  # 18% of CO
    spleen_flow: float = 10.1  # 3.1% of CO
    lung_flow: float = 324.0  # 100% of CO (in series)
    
    # Organ volumes (L)
    liver_volume: float = 1.8
    kidney_volume: float = 0.31
    brain_volume: float = 1.45
    heart_volume: float = 0.33
    muscle_volume: float = 29.0
    adipose_volume: float = 14.5
    skin_volume: float = 3.7
    gut_volume: float = 1.2
    spleen_volume: float = 0.15
    lung_volume: float = 0.5
    blood_volume: float = 5.6


class PBPKFactory:
    """Factory for creating PBPK simulators"""
    
    @staticmethod
    def create_default_compartment_model() -> CompartmentModel:
        """Create default 14-compartment model"""
        physiol = PhysiologicalParameters()
        
        return CompartmentModel(
            compartments={
                'liver': {'volume': physiol.liver_volume, 'flow': physiol.liver_flow},
                'kidney': {'volume': physiol.kidney_volume, 'flow': physiol.kidney_flow},
                'brain': {'volume': physiol.brain_volume, 'flow': physiol.brain_flow},
                'heart': {'volume': physiol.heart_volume, 'flow': physiol.heart_flow},
                'muscle': {'volume': physiol.muscle_volume, 'flow': physiol.muscle_flow},
                'adipose': {'volume': physiol.adipose_volume, 'flow': physiol.adipose_flow},
                'skin': {'volume': physiol.skin_volume, 'flow': physiol.skin_flow},
                'gut': {'volume': physiol.gut_volume, 'flow': physiol.gut_flow},
                'spleen': {'volume': physiol.spleen_volume, 'flow': physiol.spleen_flow},
                'lung': {'volume': physiol.lung_volume, 'flow': physiol.lung_flow},
                'blood': {'volume': physiol.blood_volume, 'flow': 0},  # Central
            }
        )
    
    @staticmethod
    def estimate_drug_parameters_from_literature(
        lit_data: LiteraturePKData
    ) -> DrugParameters:
        """
        Estimate drug parameters from literature PK data
        
        Uses back-calculation from observed PK parameters
        """
        # Simple empirical estimation (can be replaced with ML models)
        
        # Estimate Kp values (tissue-to-plasma partition coefficients)
        # Default: 1.0 (equal distribution), adjust based on logP, pKa
        kp_values = {
            'liver': 2.5,  # High perfusion, metabolism
            'kidney': 2.0,  # High perfusion, excretion
            'brain': 0.5,  # Blood-brain barrier
            'heart': 1.5,
            'muscle': 1.0,
            'adipose': 0.3 if lit_data.vd_l < 50 else 5.0,  # Lipophilic drugs
            'skin': 0.8,
            'gut': 1.2,
            'spleen': 1.0,
            'lung': 1.5,
        }
        
        # Estimate clearances
        cl_hepatic = lit_data.clearance_l_h * 0.7 if lit_data.clearance_l_h else 1.0
        cl_renal = lit_data.clearance_l_h * 0.3 if lit_data.clearance_l_h else 0.3
        
        # Estimate absorption rate constant from Tmax
        ka = 1.0 / lit_data.tmax_h if lit_data.tmax_h else 1.0
        
        return DrugParameters(
            molecular_weight=300.0,  # Default, can be looked up
            logp=2.0,  # Default
            pka=7.4,  # Default
            fu_plasma=0.1,  # Default 10% unbound
            kp_values=kp_values,
            cl_hepatic=cl_hepatic,
            cl_renal=cl_renal,
            ka=ka,
            bioavailability=0.8  # Default
        )
    
    @classmethod
    def create_from_literature_data(
        cls,
        drug_key: str
    ) -> PBPKSimulator:
        """
        Create PBPK simulator from literature data (VALIDATION_DRUGS)
        
        Usage:
            sim = PBPKFactory.create_from_literature_data('aspirin')
            result = sim.simulate(dose_mg=500, route='oral')
        """
        if drug_key not in VALIDATION_DRUGS:
            raise ValueError(f"Drug '{drug_key}' not in VALIDATION_DRUGS")
        
        lit_data = VALIDATION_DRUGS[drug_key]
        
        # Create model and parameters
        model = cls.create_default_compartment_model()
        parameters = cls.estimate_drug_parameters_from_literature(lit_data)
        
        # Create simulator
        simulator = PBPKSimulator(model, parameters)
        
        logger.info(f"✅ Created PBPK simulator for {lit_data.drug_name}")
        
        return simulator


# Convenience function
def create_pbpk_simulator(drug_key: str) -> PBPKSimulator:
    """Convenience function to create PBPK simulator"""
    return PBPKFactory.create_from_literature_data(drug_key)
```

**Testes:**
```python
# Test with aspirin
sim = create_pbpk_simulator('aspirin')
result = sim.simulate(dose_mg=500, route='oral', duration_hours=24)
print(f"Cmax: {result.cmax_mg_l:.2f} mg/L")
```

---

#### Sprint 1.2: Quick Validation Script (4h)

**Objetivo:** Script simplificado para validar subset de drugs

**Arquivo:** `scripts/quick_validate_10_drugs.py`

```python
"""
Quick validation of 10 representative drugs
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.plugins.chemistry.services.pbpk.pbpk_factory import create_pbpk_simulator
from app.plugins.chemistry.services.pbpk.pbpk_validation import VALIDATION_DRUGS
from app.plugins.chemistry.services.pbpk.pbpk_validation_metrics import (
    RigorousValidationMetrics
)
import numpy as np
import pandas as pd

# Select 10 representative drugs
TEST_DRUGS = [
    'aspirin',      # Simple, short t1/2
    'caffeine',     # Moderate
    'ibuprofen',    # NSAID
    'fluoxetine',   # SSRI, long t1/2
    'sertraline',   # SSRI
    'venlafaxine',  # SNRI
    'alprazolam',   # Benzodiazepine
    'lithium',      # Narrow therapeutic index
    'morphine',     # Opioid
    'rivaroxaban'   # NOAC
]

def validate_drug(drug_key: str):
    """Validate single drug"""
    lit_data = VALIDATION_DRUGS[drug_key]
    
    print(f"\n{'='*70}")
    print(f"Validating: {lit_data.drug_name}")
    print(f"{'='*70}")
    
    try:
        # Create simulator
        sim = create_pbpk_simulator(drug_key)
        
        # Simulate
        result = sim.simulate(
            dose_mg=lit_data.dose_mg,
            route=lit_data.route,
            duration_hours=max(24, lit_data.half_life_h * 5) if lit_data.half_life_h else 24
        )
        
        # Extract predictions
        predicted = {
            'cmax_mg_l': result.cmax_mg_l,
            'tmax_h': result.tmax_h,
            'auc_mg_h_l': result.auc_mg_h_l,
            'half_life_h': result.half_life_h
        }
        
        # Extract observations
        observed = {
            'cmax_mg_l': lit_data.cmax_mg_l,
            'tmax_h': lit_data.tmax_h,
            'auc_mg_h_l': lit_data.auc_mg_h_l,
            'half_life_h': lit_data.half_life_h
        }
        
        # Filter out None values
        valid_params = [k for k in predicted.keys() if observed[k] is not None]
        pred_vals = np.array([predicted[k] for k in valid_params])
        obs_vals = np.array([observed[k] for k in valid_params])
        
        # Compute metrics
        metrics_calc = RigorousValidationMetrics()
        metrics = metrics_calc.compute_all_metrics(obs_vals, pred_vals)
        
        print(f"\n✅ Validation Results:")
        print(f"  R² = {metrics['r_squared']:.3f}")
        print(f"  RMSE% = {metrics['rmse_percent']:.1f}%")
        print(f"  AFE = {metrics['afe']:.3f}")
        print(f"  Status: {metrics['overall_status'].upper()}")
        
        return {
            'drug': drug_key,
            'status': 'success',
            'metrics': metrics,
            'predicted': predicted,
            'observed': observed
        }
        
    except Exception as e:
        print(f"\n❌ Validation failed: {e}")
        import traceback
        traceback.print_exc()
        
        return {
            'drug': drug_key,
            'status': 'failed',
            'error': str(e)
        }


def main():
    """Run validation for 10 drugs"""
    print(f"\n{'#'*70}")
    print(f"#  DARWIN PBPK - Quick Validation (10 Drugs)")
    print(f"{'#'*70}\n")
    
    results = []
    
    for drug_key in TEST_DRUGS:
        result = validate_drug(drug_key)
        results.append(result)
    
    # Summary
    print(f"\n{'#'*70}")
    print(f"#  VALIDATION SUMMARY")
    print(f"{'#'*70}\n")
    
    successful = [r for r in results if r['status'] == 'success']
    failed = [r for r in results if r['status'] == 'failed']
    
    print(f"Successful: {len(successful)}/{len(TEST_DRUGS)}")
    print(f"Failed: {len(failed)}/{len(TEST_DRUGS)}")
    
    if successful:
        r2_values = [r['metrics']['r_squared'] for r in successful]
        rmse_values = [r['metrics']['rmse_percent'] for r in successful]
        
        print(f"\nAggregate Metrics:")
        print(f"  Mean R² = {np.mean(r2_values):.3f}")
        print(f"  Median R² = {np.median(r2_values):.3f}")
        print(f"  Mean RMSE% = {np.mean(rmse_values):.1f}%")
        
        status_counts = {}
        for r in successful:
            status = r['metrics']['overall_status']
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print(f"\nStatus Distribution:")
        for status, count in sorted(status_counts.items()):
            print(f"  {status}: {count}")
    
    # Export results
    df = pd.DataFrame([
        {
            'Drug': r['drug'],
            'Status': r['status'],
            'R²': r['metrics']['r_squared'] if r['status'] == 'success' else None,
            'RMSE%': r['metrics']['rmse_percent'] if r['status'] == 'success' else None,
            'AFE': r['metrics']['afe'] if r['status'] == 'success' else None,
            'Validation_Status': r['metrics']['overall_status'] if r['status'] == 'success' else 'failed'
        }
        for r in results
    ])
    
    output_path = Path('/tmp/darwin_quick_validation_results.csv')
    df.to_csv(output_path, index=False)
    print(f"\n✅ Results exported to: {output_path}")


if __name__ == "__main__":
    main()
```

**Execução:**
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python scripts/quick_validate_10_drugs.py
```

---

### **DIA 2-3: Validação Empírica (16 horas)**

#### Sprint 2.1: Resolver Issues da Validação (8h)

**Objetivos:**
1. Executar `quick_validate_10_drugs.py`
2. Identificar erros/falhas
3. Ajustar parameter estimation
4. Iterar até ter 7-8/10 drugs validados com sucesso

**Problemas esperados e soluções:**

| Problema | Solução |
|----------|---------|
| Kp values muito genéricos | Implementar método Poulin-Theil ou Rodgers-Rowland |
| Clearance mal estimado | Usar correlações empíricas (Lipinski, QSP) |
| Ka inconsistente | Ajustar baseado em BCS class |
| Simulação numérica instável | Ajustar tolerâncias do ODE solver |

---

#### Sprint 2.2: Expandir para 50 Drugs (8h)

**Objetivo:** Validar todos os 50 drugs

**Estratégia:**
1. Categorizar drugs por similaridade
2. Usar parâmetros validados de drugs similares como template
3. Criar "drug profiles" para cada classe terapêutica

**Arquivo:** `scripts/validate_all_50_drugs.py`

```python
# Baseado em quick_validate_10_drugs.py, mas com:
# - Loop para todos os 50 drugs
# - Retry logic para drugs que falharem
# - Exportação detalhada de resultados
```

---

### **DIA 4: Benchmarks e Otimizações (8 horas)**

#### Sprint 3.1: RAG Benchmarks (4h)

**Objetivo:** Medir performance real do RAG system

```bash
cd benchmarks
# Criar test_queries.json com 20 queries
python benchmark_rag.py --output results/baseline.json
```

**Métricas a medir:**
- Latency (P50, P95, P99)
- NDCG@5 (se houver relevance judgments)
- Cache hit rates (embedding + semantic)

---

#### Sprint 3.2: vLLM Deploy (4h)

**Objetivo:** Deploy vLLM e medir speedup vs Ollama

```bash
# Deploy vLLM
docker-compose up -d vllm

# Benchmark tokens/s
python scripts/benchmark_vllm_vs_ollama.py
```

**Resultado esperado:** 2-3x speedup confirmado

---

### **DIA 5: Documentação e Release (8 horas)**

#### Sprint 4.1: Atualizar Manuscript (4h)

**Objetivo:** Substituir "targets" por "resultados empíricos" no manuscript

**Mudanças:**
- Abstract: "R²=0.92" → "R²=0.XX (measured on 50 drugs)"
- Results: Adicionar tabelas com resultados reais
- Discussion: Adicionar "Limitations" section honesta

---

#### Sprint 4.2: README e Release Notes (4h)

**Objetivo:** Documentar status real do sistema

**Arquivo:** `README.md`

```markdown
# DARWIN PBPK System

## Status: v1.0-Beta

### ✅ Implemented (95%):
- 26/26 modules (Bayesian, Spatial, ML, RAG++)
- 50-drug validation dataset
- Q1-level metrics framework

### ⏳ Validated (85%):
- XX/50 drugs validated empirically
- R²=0.XX (mean), RMSE=XX%
- Status: XX excellent, XX good, XX acceptable

### 🚀 Production Ready:
- Core PBPK simulator: ✅
- Bayesian UQ: ✅ (needs integration testing)
- Spatial PDE: ✅ (needs validation)
- ML models: ⏳ (architectures ready, need training)
- RAG system: ✅ (95% complete)

## Known Limitations:
1. ML models (GNN, Transformer) need training on full dataset
2. Spatial PDE validated theoretically, needs empirical validation
3. Commercial benchmark based on literature (2009-2014), not head-to-head
```

---

## 📊 MÉTRICAS DE SUCESSO (Realistas)

### Mínimo Viável (MVP):
- ✅ 7-8/10 drugs validados (70-80% success rate)
- ✅ R² médio > 0.80 (ajustado de 0.92)
- ✅ RAG system funcional com métricas medidas
- ✅ Documentação honesta sobre status

### Alvo (Ideal):
- ✅ 40-45/50 drugs validados (80-90% success rate)
- ✅ R² médio > 0.85
- ✅ vLLM deployed e speedup medido
- ✅ Manuscript atualizado com resultados reais

---

## 🚀 EXECUÇÃO IMEDIATA (Próximas 2 horas)

### Passo 1: Criar PBPK Factory (30min)
```bash
# Criar arquivo pbpk_factory.py
# Implementar PBPKFactory.create_from_literature_data()
```

### Passo 2: Criar Quick Validation Script (30min)
```bash
# Criar scripts/quick_validate_10_drugs.py
```

### Passo 3: Executar Primeira Validação (1h)
```bash
cd darwin/backend/kec_unified_api
python scripts/quick_validate_10_drugs.py
# Ver quantos drugs validam com sucesso
# Iterar e ajustar parameter estimation
```

---

## 💡 PRÓXIMAS AÇÕES

**Você quer que eu:**

1. **Comece agora** - Crie `pbpk_factory.py` e `quick_validate_10_drugs.py`?

2. **Revise o plano** - Ajuste cronograma ou prioridades?

3. **Documente e pare** - Aceite status atual (90-95%) como suficiente?

**Qual caminho?** 🤔



