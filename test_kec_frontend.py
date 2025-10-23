#!/usr/bin/env python3
"""
Test KEC Frontend Integration
"""

import requests
import json
import time

def test_kec_frontend_integration():
    """Test KEC frontend integration with backend"""
    print("🧬 TESTE DE INTEGRAÇÃO FRONTEND KEC")
    print("=" * 60)
    print("KEC = Curvatura, Entropia e Coerência")
    print("=" * 60)
    
    base_url = "http://localhost:8091"
    results = {
        "total_tests": 0,
        "passed": 0,
        "failed": 0,
        "details": []
    }
    
    def run_test(test_name, test_func):
        """Executa um teste e registra o resultado"""
        results["total_tests"] += 1
        print(f"\n🔍 {test_name}")
        print("-" * 40)
        
        try:
            success = test_func()
            if success:
                results["passed"] += 1
                results["details"].append(f"✅ {test_name}: PASSED")
                print(f"✅ {test_name}: PASSED")
            else:
                results["failed"] += 1
                results["details"].append(f"❌ {test_name}: FAILED")
                print(f"❌ {test_name}: FAILED")
        except Exception as e:
            results["failed"] += 1
            results["details"].append(f"❌ {test_name}: ERROR - {e}")
            print(f"❌ {test_name}: ERROR - {e}")
    
    # Teste 1: Health Check
    def test_health():
        response = requests.get(f"{base_url}/api/v1/kec-validation/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"Status: {data.get('status')}")
            print(f"Módulos: {len(data.get('modules', {}))}")
            return data.get('status') == 'healthy'
        return False
    
    # Teste 2: Summary
    def test_summary():
        response = requests.get(f"{base_url}/api/v1/kec-validation/summary", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Capabilities: {len(data.get('data', {}).get('capabilities', {}))}")
            return data.get('success') == True
        return False
    
    # Teste 3: MicroCT Validation (Frontend Data Format)
    def test_microct_frontend_format():
        # Dados no formato que o frontend enviaria
        frontend_data = {
            "sample_id": "frontend_test_sample",
            "material_type": "PCL",
            "voxel_size_um": 10.0,
            "image_dimensions": [512, 512, 512],
            "bit_depth": 16,
            "threshold_method": "Otsu",
            "porosity_percent": 75.0,
            "connectivity_percent": 85.0,
            "tortuosity_mean": 1.5,
            "aspect_ratio_mean": 1.8,
            "sphericity_mean": 0.65,
            "surface_area_mm2": 1250.0,
            # KEC Parameters (formato frontend)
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
            "coherence_consistency": 0.80
        }
        
        response = requests.post(
            f"{base_url}/api/v1/kec-validation/microct/validate",
            json=frontend_data,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Message: {data.get('message')}")
            return data.get('success') == True
        else:
            print(f"Error: {response.text[:200]}")
            return False
    
    # Teste 4: Scaffolds Validation (Frontend Data Format)
    def test_scaffolds_frontend_format():
        frontend_data = {
            "sample_id": "frontend_scaffold_test",
            "material_type": "PCL",
            # KEC Parameters (formato frontend)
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
            json=frontend_data,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Message: {data.get('message')}")
            return data.get('success') == True
        else:
            print(f"Error: {response.text[:200]}")
            return False
    
    # Teste 5: CFD Validation (Frontend Data Format)
    def test_cfd_frontend_format():
        frontend_data = {
            "sample_id": "frontend_cfd_test",
            "material_type": "PCL",
            # KEC Parameters (formato frontend)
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
            json=frontend_data,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Message: {data.get('message')}")
            return data.get('success') == True
        else:
            print(f"Error: {response.text[:200]}")
            return False
    
    # Teste 6: PBPK Validation (Frontend Data Format)
    def test_pbpk_frontend_format():
        frontend_data = {
            "sample_id": "frontend_pbpk_test",
            "material_type": "PCL",
            # KEC Parameters (formato frontend)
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
            json=frontend_data,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Message: {data.get('message')}")
            return data.get('success') == True
        else:
            print(f"Error: {response.text[:200]}")
            return False
    
    # Teste 7: Statistical Analysis (Frontend Data Format)
    def test_statistical_frontend_format():
        frontend_data = {
            "analysis_type": "descriptive",
            "data": [75.2, 74.8, 75.5, 74.9, 75.1, 75.3, 74.7, 75.0],
            "variable_name": "porosity_percent",
            "confidence_level": 0.95
        }
        
        response = requests.post(
            f"{base_url}/api/v1/kec-validation/statistical/analyze",
            json=frontend_data,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Analysis Type: {data.get('data', {}).get('analysis_type')}")
            return data.get('success') == True
        else:
            print(f"Error: {response.text[:200]}")
            return False
    
    # Teste 8: Reference Datasets
    def test_reference_datasets():
        response = requests.get(f"{base_url}/api/v1/kec-validation/datasets/reference", timeout=10)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Datasets: {len(data.get('data', {}).get('datasets', []))}")
            return data.get('success') == True
        else:
            print(f"Error: {response.text[:200]}")
            return False
    
    # Executar todos os testes
    print("🚀 Iniciando testes de integração frontend...")
    
    run_test("Health Check", test_health)
    run_test("Summary", test_summary)
    run_test("MicroCT Validation (Frontend Format)", test_microct_frontend_format)
    run_test("Scaffolds Validation (Frontend Format)", test_scaffolds_frontend_format)
    run_test("CFD Validation (Frontend Format)", test_cfd_frontend_format)
    run_test("PBPK Validation (Frontend Format)", test_pbpk_frontend_format)
    run_test("Statistical Analysis (Frontend Format)", test_statistical_frontend_format)
    run_test("Reference Datasets", test_reference_datasets)
    
    # Resultados finais
    print("\n" + "=" * 60)
    print("📊 RESULTADOS FINAIS - INTEGRAÇÃO FRONTEND")
    print("=" * 60)
    print(f"Total de Testes: {results['total_tests']}")
    print(f"Passou: {results['passed']}")
    print(f"Falhou: {results['failed']}")
    print(f"Taxa de Sucesso: {(results['passed'] / results['total_tests'] * 100):.1f}%")
    
    print("\n📋 Detalhes dos Testes:")
    for detail in results['details']:
        print(f"  {detail}")
    
    if results['failed'] == 0:
        print("\n🎉 TODOS OS TESTES DE INTEGRAÇÃO FRONTEND PASSARAM!")
        print("✅ Frontend KEC Validation está pronto para uso!")
        print("🧬 Curvatura, Entropia e Coerência - FRONTEND INTEGRADO!")
    else:
        print(f"\n⚠️ {results['failed']} teste(s) falharam.")
        print("Verifique os detalhes acima para identificar os problemas.")
    
    return results['failed'] == 0

if __name__ == "__main__":
    success = test_kec_frontend_integration()
    exit(0 if success else 1)
