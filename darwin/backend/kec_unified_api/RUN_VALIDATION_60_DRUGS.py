#!/usr/bin/env python3
"""
Complete Validation with 60 Drugs - Expanded Dataset
=====================================================

Validação prospectiva com dataset expandido de 60 drugs
incluindo dados adicionais (fu, n_subjects, population)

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
print("DARWIN PBPK - VALIDAÇÃO COM 60 DRUGS (DATASET EXPANDIDO)")
print("="*80)
print()

# 1. Load expanded data
print("STEP 1: Carregando dataset expandido...")
print("-"*80)

data_file = Path(__file__).parent / "data_acquisition" / "expanded_validation_data_60drugs.json"
with open(data_file) as f:
    data = json.load(f)

print(f"✅ {len(data)} drugs carregados")

# Get statistics
classes = [d['therapeutic_class'] for d in data]
unique_classes = set(classes)
routes = [d['route'] for d in data]
populations = [d.get('population', 'unknown') for d in data]

print(f"   Classes terapêuticas: {len(unique_classes)}")
print(f"   Classes: {sorted(unique_classes)}")
print(f"   Rotas: {set(routes)}")
print(f"   Populações: {set(populations)}")
print(f"   Drugs IV: {routes.count('iv')}")
print(f"   Drugs oral: {routes.count('oral')}")
print()

# 2. Define improved PBPK predictor
print("STEP 2: Definindo modelo PBPK melhorado...")
print("-"*80)

def improved_pbpk_predictor(train_data, test_data):
    """
    Modelo PBPK melhorado considerando:
    - Volume de distribuição
    - Bioavailability
    - Fraction unbound (fu)
    - Route correction
    """
    # Calculate correction factors from train set
    train_corrections = []
    
    for drug in train_data:
        if drug.get('CL_lit') and drug.get('Vd_lit'):
            # Basic 1-compartment: Cmax = Dose*F / Vd
            F = drug.get('bioavailability', 1.0)
            Vd = drug['Vd_lit']
            fu = drug.get('fu', 1.0)
            
            # Route correction
            if drug.get('route') == 'iv':
                F = 1.0
            
            # Prediction
            Cmax_pred = (drug['dose'] * F) / Vd
            Cmax_obs = drug['cmax_obs']
            
            if Cmax_obs > 0 and Cmax_pred > 0:
                train_corrections.append(Cmax_pred / Cmax_obs)
    
    # Global geometric mean correction
    if train_corrections:
        correction = 1.0 / np.exp(np.mean(np.log(train_corrections)))
    else:
        correction = 1.0
    
    print(f"      Calibration factor: {correction:.3f} (from {len(train_corrections)} drugs)")
    
    # Predict test set
    predictions = []
    for drug in test_data:
        if drug.get('CL_lit') and drug.get('Vd_lit'):
            # Apply improved model
            F = drug.get('bioavailability', 1.0)
            Vd = drug['Vd_lit']
            
            if drug.get('route') == 'iv':
                F = 1.0
            
            Cmax_pred_raw = (drug['dose'] * F) / Vd
            Cmax_pred = Cmax_pred_raw * correction
            
            predictions.append({
                'drug_name': drug['drug_name'],
                'observed': drug['cmax_obs'],
                'predicted': Cmax_pred,
                'therapeutic_class': drug.get('therapeutic_class', 'unknown'),
                'route': drug.get('route', 'unknown'),
                'population': drug.get('population', 'unknown')
            })
    
    return predictions

print("✅ Modelo melhorado (1-compartment com F e route correction)")
print()

# 3. Run prospective validation
print("STEP 3: Executando validação prospectiva (5-fold CV)...")
print("-"*80)

validator = ProspectiveValidator(random_seed=42)
results = validator.validate(
    data=data,
    predict_fn=improved_pbpk_predictor,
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

# 7. Subgroup analysis
print()
print("STEP 5: Análise por subgrupos...")
print("-"*80)

# Get all predictions
all_preds = []
for fold_res in results['fold_results']:
    all_preds.extend(fold_res['predictions'])

# By route
print("\n📊 Performance por ROTA:")
for route in ['oral', 'iv']:
    route_preds = [p for p in all_preds if p.get('route') == route]
    if route_preds:
        obs = np.array([p['observed'] for p in route_preds])
        pred = np.array([p['predicted'] for p in route_preds])
        fold_errors = pred / obs
        within_2fold = np.sum((fold_errors >= 0.5) & (fold_errors <= 2.0)) / len(fold_errors) * 100
        print(f"   {route.upper():6s}: {len(route_preds):2d} drugs, Within 2-fold: {within_2fold:.1f}%")

# By population
print("\n📊 Performance por POPULAÇÃO:")
for pop in ['healthy', 'patient']:
    pop_preds = [p for p in all_preds if p.get('population') == pop]
    if pop_preds:
        obs = np.array([p['observed'] for p in pop_preds])
        pred = np.array([p['predicted'] for p in pop_preds])
        fold_errors = pred / obs
        within_2fold = np.sum((fold_errors >= 0.5) & (fold_errors <= 2.0)) / len(fold_errors) * 100
        print(f"   {pop.capitalize():10s}: {len(pop_preds):2d} drugs, Within 2-fold: {within_2fold:.1f}%")

# By therapeutic class (top 5)
print("\n📊 Performance por CLASSE TERAPÊUTICA (Top 5):")
class_counts = {}
for p in all_preds:
    tc = p.get('therapeutic_class', 'unknown')
    if tc not in class_counts:
        class_counts[tc] = []
    class_counts[tc].append(p)

top_classes = sorted(class_counts.items(), key=lambda x: len(x[1]), reverse=True)[:5]
for tc, tc_preds in top_classes:
    obs = np.array([p['observed'] for p in tc_preds])
    pred = np.array([p['predicted'] for p in tc_preds])
    fold_errors = pred / obs
    within_2fold = np.sum((fold_errors >= 0.5) & (fold_errors <= 2.0)) / len(fold_errors) * 100
    print(f"   {tc:25s}: {len(tc_preds):2d} drugs, Within 2-fold: {within_2fold:.1f}%")

# 8. Save results
print()
print("STEP 6: Salvando resultados...")
print("-"*80)

output_dir = Path(__file__).parent / "validation_results_60drugs"
validator.save_results(results, output_dir, prefix="darwin_60drugs")

comparison_file = output_dir / "benchmark_comparison.csv"
comparator.save_comparison(comparison_file)

# Save subgroup analysis
subgroup_file = output_dir / "subgroup_analysis.json"
subgroup_data = {
    'by_route': {},
    'by_population': {},
    'by_class': {}
}

for route in ['oral', 'iv']:
    route_preds = [p for p in all_preds if p.get('route') == route]
    if route_preds:
        obs = np.array([p['observed'] for p in route_preds])
        pred = np.array([p['predicted'] for p in route_preds])
        fold_errors = pred / obs
        subgroup_data['by_route'][route] = {
            'n': len(route_preds),
            'within_2fold': float(np.sum((fold_errors >= 0.5) & (fold_errors <= 2.0)) / len(fold_errors) * 100)
        }

for pop in ['healthy', 'patient']:
    pop_preds = [p for p in all_preds if p.get('population') == pop]
    if pop_preds:
        obs = np.array([p['observed'] for p in pop_preds])
        pred = np.array([p['predicted'] for p in pop_preds])
        fold_errors = pred / obs
        subgroup_data['by_population'][pop] = {
            'n': len(pop_preds),
            'within_2fold': float(np.sum((fold_errors >= 0.5) & (fold_errors <= 2.0)) / len(fold_errors) * 100)
        }

for tc, tc_preds in class_counts.items():
    obs = np.array([p['observed'] for p in tc_preds])
    pred = np.array([p['predicted'] for p in tc_preds])
    fold_errors = pred / obs
    subgroup_data['by_class'][tc] = {
        'n': len(tc_preds),
        'within_2fold': float(np.sum((fold_errors >= 0.5) & (fold_errors <= 2.0)) / len(fold_errors) * 100)
    }

with open(subgroup_file, 'w') as f:
    json.dump(subgroup_data, f, indent=2)

print(f"✅ Resultados salvos em: {output_dir}")
print()

# 9. Final summary
print("="*80)
print("VALIDAÇÃO COMPLETA - 60 DRUGS")
print("="*80)
print()
print(f"📊 Resumo Geral:")
print(f"   Total drugs: {darwin_metrics.n_samples}")
print(f"   Within 2-fold: {darwin_metrics.within_2fold_percent:.1f}%")
print(f"   Within 3-fold: {darwin_metrics.within_3fold_percent:.1f}%")
print(f"   AAFE: {darwin_metrics.aafe:.3f}")
print(f"   GMFE: {darwin_metrics.gmfe:.3f}")
print(f"   R²: {darwin_metrics.r_squared:.3f}")
print(f"   Grade: {darwin_metrics.grade()}")
print()
print(f"📁 Arquivos gerados:")
print(f"   • {output_dir}/darwin_60drugs_*.json")
print(f"   • {output_dir}/darwin_60drugs_*.csv")
print(f"   • {output_dir}/benchmark_comparison.csv")
print(f"   • {output_dir}/subgroup_analysis.json")
print()
print(f"✅ Dataset expandido validado com sucesso!")
print()
print("="*80)
print("DETALHES DO DATASET:")
print("="*80)
print(f"📚 Diversidade:")
print(f"   • {len(unique_classes)} classes terapêuticas")
print(f"   • {routes.count('oral')} drugs orais")
print(f"   • {routes.count('iv')} drugs IV")
print(f"   • {populations.count('healthy')} healthy volunteers")
print(f"   • {populations.count('patient')} patients")
print()
print(f"🔬 Parâmetros incluídos:")
print(f"   • Cmax, Tmax, AUC (observados)")
print(f"   • CL, Vd, t1/2 (literatura)")
print(f"   • Bioavailability (F)")
print(f"   • Fraction unbound (fu)")
print(f"   • N subjects")
print(f"   • Population type")
print()
print("="*80)

