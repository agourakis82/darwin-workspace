#!/usr/bin/env python3
"""
Teste Corrigido do Sistema KEC Validation
"""

import requests
import json

def test_kec_corrected():
    """Teste com estrutura de dados corrigida"""
    print("🧬 TESTE CORRIGIDO - KEC VALIDATION SYSTEM")
    print("=" * 60)
    
    base_url = "http://localhost:8091"
    
    # Teste 1: Scaffolds Validation com estrutura correta
    print("\n🔍 Testando Scaffolds Validation...")
    test_data = {
        "sample_id": "test_scaffold_corrected",
        "material_type": "PCL",
        # KEC Parameters (direto no nível raiz)
        "mean_curvature_um": 0.012,
        "gaussian_curvature_um2": 0.0008,
        "curvature_anisotropy": 0.25,
        "structural_entropy": 4.2,
        "pore_entropy": 3.8,
        "connectivity_entropy": 2.9,
        "entropy_uniformity": 0.75,
        "structural_coherence": 0.82,
        "pore_coherence": 0.78,
        "spatial_coherence": 0.85,
        "coherence_consistency": 0.80,
        # Propriedades mecânicas
        "youngs_modulus_mpa": 12.5,
        "compressive_strength_mpa": 2.8,
        "tensile_strength_mpa": 1.2,
        # Propriedades de degradação
        "degradation_rate_percent_day": 5.2,
        "mass_loss_50_percent_days": 15.8,
        # Biocompatibilidade
        "cell_viability_percent": 95.2,
        "cell_adhesion_percent": 88.5,
        "inflammatory_response_score": 0.1
    }
    
    response = requests.post(
        f"{base_url}/api/v1/kec-validation/scaffolds/validate",
        json=test_data,
        timeout=10
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: {data.get('success')}")
        print(f"Message: {data.get('message')}")
        return True
    else:
        print(f"❌ Error: {response.text[:200]}")
        return False

def test_cfd_corrected():
    """Teste CFD com estrutura correta"""
    print("\n🔍 Testando CFD Validation...")
    test_data = {
        "sample_id": "test_cfd_corrected",
        "material_type": "PCL",
        # KEC Parameters
        "mean_curvature_um": 0.012,
        "gaussian_curvature_um2": 0.0008,
        "curvature_anisotropy": 0.25,
        "structural_entropy": 4.2,
        "pore_entropy": 3.8,
        "connectivity_entropy": 2.9,
        "entropy_uniformity": 0.75,
        "structural_coherence": 0.82,
        "pore_coherence": 0.78,
        "spatial_coherence": 0.85,
        "coherence_consistency": 0.80,
        # CFD Results
        "velocity_magnitude_ms": 0.025,
        "pressure_drop_pa": 1250.0,
        "permeability_m2": 1.2e-10,
        "tortuosity": 1.45
    }
    
    response = requests.post(
        f"{base_url}/api/v1/kec-validation/cfd/validate",
        json=test_data,
        timeout=10
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: {data.get('success')}")
        print(f"Message: {data.get('message')}")
        return True
    else:
        print(f"❌ Error: {response.text[:200]}")
        return False

def test_pbpk_corrected():
    """Teste PBPK com estrutura correta"""
    print("\n🔍 Testando PBPK Validation...")
    test_data = {
        "sample_id": "test_pbpk_corrected",
        "material_type": "PCL",
        # KEC Parameters
        "mean_curvature_um": 0.012,
        "gaussian_curvature_um2": 0.0008,
        "curvature_anisotropy": 0.25,
        "structural_entropy": 4.2,
        "pore_entropy": 3.8,
        "connectivity_entropy": 2.9,
        "entropy_uniformity": 0.75,
        "structural_coherence": 0.82,
        "pore_coherence": 0.78,
        "spatial_coherence": 0.85,
        "coherence_consistency": 0.80,
        # PBPK Results
        "cmax_mg_l": 4.5,
        "tmax_h": 0.75,
        "auc_mg_h_l": 12.3,
        "half_life_h": 0.3,
        "clearance_l_h": 35.0,
        "vd_l": 170.0
    }
    
    response = requests.post(
        f"{base_url}/api/v1/kec-validation/pbpk/validate",
        json=test_data,
        timeout=10
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: {data.get('success')}")
        print(f"Message: {data.get('message')}")
        return True
    else:
        print(f"❌ Error: {response.text[:200]}")
        return False

if __name__ == "__main__":
    print("🚀 Iniciando testes corrigidos...")
    
    results = []
    results.append(test_kec_corrected())
    results.append(test_cfd_corrected())
    results.append(test_pbpk_corrected())
    
    print("\n" + "=" * 60)
    print("📊 RESULTADOS")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Passou: {passed}/{total}")
    print(f"Taxa de Sucesso: {(passed/total*100):.1f}%")
    
    if passed == total:
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        print("✅ Sistema KEC Validation está funcionando!")
    else:
        print(f"\n⚠️ {total-passed} teste(s) falharam.")
