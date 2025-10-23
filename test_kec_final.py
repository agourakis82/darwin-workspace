#!/usr/bin/env python3
"""
Teste Final Abrangente do Sistema KEC Validation
"""

import requests
import json
import time

def test_kec_system():
    """Teste completo do sistema KEC Validation"""
    print("🧬 TESTE FINAL ABRANGENTE - KEC VALIDATION SYSTEM")
    print("=" * 80)
    print("KEC = Curvatura, Entropia e Coerência")
    print("=" * 80)
    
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
        print("-" * 60)
        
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
    
    # Teste 3: MicroCT Validation
    def test_microct_validation():
        test_data = {
            "sample_id": "test_sample_final",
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
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Message: {data.get('message')}")
            return data.get('success') == True
        return False
    
    # Teste 4: Scaffolds Validation
    def test_scaffolds_validation():
        test_data = {
            "sample_id": "test_scaffold_final",
            "material_type": "PCL",
            "porosity_percent": 75.0,
            "pore_size_mean_um": 150.0,
            "mechanical_properties": {
                "young_modulus_mpa": 12.5,
                "compressive_strength_mpa": 2.8,
                "tensile_strength_mpa": 1.2
            },
            "degradation_properties": {
                "degradation_rate_percent_per_week": 5.2,
                "mass_loss_percent": 15.8
            },
            "biocompatibility": {
                "cell_viability_percent": 95.2,
                "cytotoxicity_score": 0.1
            },
            "kec_parameters": {
                "structural_coherence": 0.82,
                "pore_coherence": 0.78,
                "spatial_coherence": 0.85,
                "structural_entropy": 4.2,
                "pore_entropy": 3.8,
                "connectivity_entropy": 2.9
            }
        }
        
        response = requests.post(
            f"{base_url}/api/v1/kec-validation/scaffolds/validate",
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Message: {data.get('message')}")
            return data.get('success') == True
        return False
    
    # Teste 5: CFD Validation
    def test_cfd_validation():
        test_data = {
            "sample_id": "test_cfd_final",
            "material_type": "PCL",
            "porosity_percent": 75.0,
            "pore_size_mean_um": 150.0,
            "cfd_results": {
                "velocity_magnitude_ms": 0.025,
                "pressure_drop_pa": 1250.0,
                "permeability_m2": 1.2e-10,
                "tortuosity": 1.45
            },
            "kec_parameters": {
                "structural_coherence": 0.82,
                "pore_coherence": 0.78,
                "spatial_coherence": 0.85,
                "structural_entropy": 4.2,
                "pore_entropy": 3.8
            }
        }
        
        response = requests.post(
            f"{base_url}/api/v1/kec-validation/cfd/validate",
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Message: {data.get('message')}")
            return data.get('success') == True
        return False
    
    # Teste 6: PBPK Validation
    def test_pbpk_validation():
        test_data = {
            "sample_id": "test_pbpk_final",
            "material_type": "PCL",
            "porosity_percent": 75.0,
            "pore_size_mean_um": 150.0,
            "pbpk_results": {
                "cmax_mg_l": 4.5,
                "tmax_h": 0.75,
                "auc_mg_h_l": 12.3,
                "half_life_h": 0.3,
                "clearance_l_h": 35.0,
                "vd_l": 170.0
            },
            "kec_parameters": {
                "structural_coherence": 0.82,
                "pore_coherence": 0.78,
                "spatial_coherence": 0.85,
                "structural_entropy": 4.2,
                "pore_entropy": 3.8
            }
        }
        
        response = requests.post(
            f"{base_url}/api/v1/kec-validation/pbpk/validate",
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Message: {data.get('message')}")
            return data.get('success') == True
        return False
    
    # Teste 7: Statistical Analysis
    def test_statistical_analysis():
        test_data = {
            "analysis_type": "descriptive",
            "data": [75.2, 74.8, 75.5, 74.9, 75.1, 75.3, 74.7, 75.0],
            "variable_name": "porosity_percent",
            "confidence_level": 0.95
        }
        
        response = requests.post(
            f"{base_url}/api/v1/kec-validation/statistical/analyze",
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Analysis Type: {data.get('data', {}).get('analysis_type')}")
            return data.get('success') == True
        return False
    
    # Teste 8: Sensitivity Analysis
    def test_sensitivity_analysis():
        test_data = {
            "parameters": {
                "porosity": {"value": 75.0, "range": [70.0, 80.0]},
                "pore_size": {"value": 150.0, "range": [100.0, 200.0]},
                "coherence": {"value": 0.82, "range": [0.7, 0.9]}
            },
            "output_metric": "mechanical_strength",
            "sensitivity_method": "sobol"
        }
        
        response = requests.post(
            f"{base_url}/api/v1/kec-validation/sensitivity/analyze",
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Method: {data.get('data', {}).get('sensitivity_method')}")
            return data.get('success') == True
        return False
    
    # Teste 9: Benchmarks Validation
    def test_benchmarks_validation():
        test_data = {
            "validation_type": "microct",
            "sample_id": "benchmark_test",
            "results": {
                "porosity_percent": 75.2,
                "connectivity_percent": 85.3,
                "tortuosity_mean": 1.45,
                "execution_time_seconds": 45.0,
                "memory_usage_mb": 512.0
            }
        }
        
        response = requests.post(
            f"{base_url}/api/v1/kec-validation/benchmarks/validate",
            json=test_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Validation Type: {data.get('data', {}).get('validation_type')}")
            return data.get('success') == True
        return False
    
    # Teste 10: Reference Datasets
    def test_reference_datasets():
        response = requests.get(f"{base_url}/api/v1/kec-validation/datasets/reference", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Datasets: {len(data.get('data', {}).get('datasets', []))}")
            return data.get('success') == True
        return False
    
    # Executar todos os testes
    print("🚀 Iniciando testes abrangentes...")
    
    run_test("Health Check", test_health)
    run_test("Summary", test_summary)
    run_test("MicroCT Validation", test_microct_validation)
    run_test("Scaffolds Validation", test_scaffolds_validation)
    run_test("CFD Validation", test_cfd_validation)
    run_test("PBPK Validation", test_pbpk_validation)
    run_test("Statistical Analysis", test_statistical_analysis)
    run_test("Sensitivity Analysis", test_sensitivity_analysis)
    run_test("Benchmarks Validation", test_benchmarks_validation)
    run_test("Reference Datasets", test_reference_datasets)
    
    # Resultados finais
    print("\n" + "=" * 80)
    print("📊 RESULTADOS FINAIS")
    print("=" * 80)
    print(f"Total de Testes: {results['total_tests']}")
    print(f"Passou: {results['passed']}")
    print(f"Falhou: {results['failed']}")
    print(f"Taxa de Sucesso: {(results['passed'] / results['total_tests'] * 100):.1f}%")
    
    print("\n📋 Detalhes dos Testes:")
    for detail in results['details']:
        print(f"  {detail}")
    
    if results['failed'] == 0:
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        print("✅ Sistema KEC Validation está 100% funcional!")
        print("🧬 Curvatura, Entropia e Coerência - VALIDADO!")
    else:
        print(f"\n⚠️ {results['failed']} teste(s) falharam.")
        print("Verifique os detalhes acima para identificar os problemas.")
    
    return results['failed'] == 0

if __name__ == "__main__":
    success = test_kec_system()
    exit(0 if success else 1)
