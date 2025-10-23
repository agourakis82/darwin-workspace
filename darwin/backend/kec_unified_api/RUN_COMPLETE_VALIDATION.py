#!/usr/bin/env python3
"""
Complete Validation with Example Data
======================================

Demonstra a validação prospectiva completa usando dados de exemplo realistas.

Este script:
1. Carrega 30 drugs com dados realistas
2. Executa validação prospectiva com 5-fold CV
3. Compara com benchmarks (Simcyp/GastroPlus)
4. Gera resultados para publicação

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import json
import sys
from pathlib import Path
import numpy as np

# Add paths
sys.path.insert(0, str(Path(__file__).parent / 'pbpk_validation'))
sys.path.insert(0, str(Path(__file__).parent / 'data_acquisition'))

from pbpk_validation import ProspectiveValidator, BenchmarkComparator
from pbpk_metrics import print_metrics_report

print("="*80)
print("DARWIN PBPK - VALIDAÇÃO COMPLETA COM DADOS REALISTAS")
print("="*80)
print()

# 1. Load example data
print("STEP 1: Carregando dados...")
print("-"*80)

data_file = Path(__file__).parent / "data_acquisition" / "example_validation_data.json"
with open(data_file) as f:
    data = json.load(f)

print(f"✅ {len(data)} drugs carregados")
print(f"   Classes terapêuticas: {len(set(d['therapeutic_class'] for d in data))}")
print()

# 2. Define simple PBPK predictor (demonstration)
print("STEP 2: Definindo modelo PBPK...")
print("-"*80)

def simple_pbpk_predictor(train_data, test_data):
    """
    Modelo PBPK simplificado para demonstração
    
    Em uma aplicação real, você substituiria isso pelo seu modelo PBPK completo.
    """
    # Calculate global correction factor from train set
    train_errors = []
    for drug in train_data:
        if drug.get('CL_lit') and drug.get('Vd_lit'):
            # Simple prediction: Cmax = Dose / Vd
            Cmax_pred = drug['dose'] / drug['Vd_lit']
            Cmax_obs = drug['cmax_obs']
            if Cmax_obs > 0:
                train_errors.append(Cmax_pred / Cmax_obs)
    
    # Geometric mean correction
    if train_errors:
        correction = 1.0 / np.exp(np.mean(np.log(train_errors)))
    else:
        correction = 1.0
    
    # Predict test set
    predictions = []
    for drug in test_data:
        if drug.get('CL_lit') and drug.get('Vd_lit'):
            # Apply calibrated model
            Cmax_pred_raw = drug['dose'] / drug['Vd_lit']
            Cmax_pred = Cmax_pred_raw * correction
            
            predictions.append({
                'drug_name': drug['drug_name'],
                'observed': drug['cmax_obs'],
                'predicted': Cmax_pred
            })
    
    return predictions

print("✅ Modelo definido (1-compartment simplificado)")
print()

# 3. Run prospective validation
print("STEP 3: Executando validação prospectiva (5-fold CV)...")
print("-"*80)

validator = ProspectiveValidator(random_seed=42)
results = validator.validate(
    data=data,
    predict_fn=simple_pbpk_predictor,
    n_folds=5,
    stratify_by="therapeutic_class"
)

print()

# 4. Print summary
validator.print_summary(results)

# 5. Compare with benchmarks
print()
print("STEP 4: Comparando com benchmarks da literatura...")
print("-"*80)

aggregated = validator.aggregate_results(results)

from pbpk_metrics import PBPKMetrics
darwin_metrics = PBPKMetrics(**aggregated['overall_metrics'])

comparator = BenchmarkComparator()
comparator.compare_with_literature(darwin_metrics, parameter="Cmax")
comparator.print_comparison_table()

# 6. Non-inferiority test
from benchmark_comparisons import print_non_inferiority_test

print()
print_non_inferiority_test(
    darwin_metrics,
    reference_name="Simcyp (típico)",
    reference_2fold=76.0,
    margin=10.0
)

# 7. Save results
print()
print("STEP 5: Salvando resultados...")
print("-"*80)

output_dir = Path(__file__).parent / "validation_results_example"
validator.save_results(results, output_dir, prefix="darwin_example")

comparison_file = output_dir / "benchmark_comparison.csv"
comparator.save_comparison(comparison_file)

print(f"✅ Resultados salvos em: {output_dir}")
print()

# 8. Final summary
print("="*80)
print("VALIDAÇÃO COMPLETA")
print("="*80)
print()
print(f"📊 Resumo:")
print(f"   Drugs validados: {darwin_metrics.n_samples}")
print(f"   Within 2-fold: {darwin_metrics.within_2fold_percent:.1f}%")
print(f"   AAFE: {darwin_metrics.aafe:.3f}")
print(f"   R²: {darwin_metrics.r_squared:.3f}")
print(f"   Grade: {darwin_metrics.grade()}")
print()
print(f"📁 Arquivos gerados:")
print(f"   • {output_dir}/darwin_example_*.json")
print(f"   • {output_dir}/darwin_example_*.csv")
print(f"   • {output_dir}/benchmark_comparison.csv")
print()
print(f"✅ Resultados prontos para publicação!")
print()
print("="*80)
print("PRÓXIMOS PASSOS:")
print("="*80)
print("1. Substituir simple_pbpk_predictor pelo seu modelo PBPK real")
print("2. Baixar dados reais do FDA (quando URLs estiverem corretos)")
print("3. Rodar validação com dados reais")
print("4. Usar resultados em paper científico")
print()
print("Para mais informações, veja:")
print("  • VALIDATION_FRAMEWORK_COMPLETE.md")
print("  • pbpk_validation/README_PROSPECTIVE_VALIDATION.md")
print("="*80)

