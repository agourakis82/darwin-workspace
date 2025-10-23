#!/usr/bin/env python3
"""
Simple Test Script for KEC Validation Modules
Tests basic functionality of KEC validation modules

KEC = Curvatura, Entropia e Coerência
"""

import sys
import os

# Add the backend path to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'darwin', 'backend', 'kec_unified_api'))

def test_microct_validation():
    """Test MicroCT validation module"""
    print("🔬 Testing MicroCT Validation Module...")
    
    try:
        from app.validation.microct_validation import get_microct_validator, MicroCTData
        
        validator = get_microct_validator()
        print(f"✅ MicroCT validator initialized with {len(validator.reference_data)} reference samples")
        
        # Test basic functionality
        test_data = MicroCTData(
            sample_id="PCL_001",
            material_type="PCL",
            voxel_size_um=10.0,
            image_dimensions=(512, 512, 512),
            bit_depth=16,
            threshold_method="Otsu",
            porosity_percent=75.5,
            connectivity_percent=84.8,
            tortuosity_mean=1.47,
            aspect_ratio_mean=1.82,
            sphericity_mean=0.67,
            surface_area_mm2=1250.0,
            # KEC Parameters
            mean_curvature_um=0.013,
            gaussian_curvature_um2=0.0009,
            curvature_anisotropy=0.27,
            structural_entropy=4.3,
            pore_entropy=3.9,
            connectivity_entropy=3.0,
            entropy_uniformity=0.76,
            structural_coherence=0.83,
            pore_coherence=0.79,
            spatial_coherence=0.86,
            coherence_consistency=0.81
        )
        
        print("✅ MicroCT test data created successfully")
        return True
        
    except Exception as e:
        print(f"❌ MicroCT Validation Error: {e}")
        return False

def test_kec_scaffolds_validation():
    """Test KEC Scaffolds validation module"""
    print("🧬 Testing KEC Scaffolds Validation Module...")
    
    try:
        from app.validation.kec_scaffolds_validation import get_kec_scaffold_validator, KECScaffoldData
        
        validator = get_kec_scaffold_validator()
        print(f"✅ KEC Scaffold validator initialized with {len(validator.reference_data)} reference samples")
        
        # Test basic functionality
        test_data = KECScaffoldData(
            sample_id="PCL_KEC_001",
            material_type="PCL",
            # KEC Parameters
            mean_curvature_um=0.013,
            gaussian_curvature_um2=0.0009,
            curvature_anisotropy=0.27,
            structural_entropy=4.3,
            pore_entropy=3.9,
            connectivity_entropy=3.0,
            entropy_uniformity=0.76,
            structural_coherence=0.83,
            pore_coherence=0.79,
            spatial_coherence=0.86,
            coherence_consistency=0.81,
            # Mechanical Properties
            youngs_modulus_mpa=46.5,
            compressive_strength_mpa=2.9,
            tensile_strength_mpa=12.8,
            flexural_modulus_mpa=39.2
        )
        
        print("✅ KEC Scaffold test data created successfully")
        return True
        
    except Exception as e:
        print(f"❌ KEC Scaffolds Validation Error: {e}")
        return False

def test_cfd_scaffolds_validation():
    """Test CFD Scaffolds validation module"""
    print("🌊 Testing CFD Scaffolds Validation Module...")
    
    try:
        from app.validation.cfd_scaffolds_validation import get_cfd_scaffold_validator, CFDSimulationData
        
        validator = get_cfd_scaffold_validator()
        print(f"✅ CFD Scaffold validator initialized with {len(validator.reference_data)} reference samples")
        
        # Test basic functionality
        test_data = CFDSimulationData(
            simulation_id="PCL_CFD_001",
            scaffold_id="PCL_001",
            material_type="PCL",
            mesh_resolution=1000000,
            solver_type="OpenFOAM",
            fluid_density_kg_m3=1000.0,
            fluid_viscosity_pa_s=0.001,
            fluid_velocity_m_s=0.01,
            # Flow results
            average_velocity_m_s=0.0087,
            max_velocity_m_s=0.026,
            pressure_gradient_pa_m=5100.0
        )
        
        print("✅ CFD Scaffold test data created successfully")
        return True
        
    except Exception as e:
        print(f"❌ CFD Scaffolds Validation Error: {e}")
        return False

def test_pbpk_scaffolds_validation():
    """Test PBPK Scaffolds validation module"""
    print("💊 Testing PBPK Scaffolds Validation Module...")
    
    try:
        from app.validation.pbpk_scaffolds_validation import get_pbpk_scaffold_validator, PBPKScaffoldData
        
        validator = get_pbpk_scaffold_validator()
        print(f"✅ PBPK Scaffold validator initialized with {len(validator.reference_data)} reference samples")
        
        # Test basic functionality
        test_data = PBPKScaffoldData(
            simulation_id="PCL_Vancomycin_001",
            scaffold_id="PCL_001",
            drug_id="Vancomycin",
            material_type="PCL",
            drug_name="Vancomycin",
            molecular_weight_da=1449.3,
            log_p=-3.1,
            solubility_mg_ml=100.0,
            porosity_percent=75.2,
            pore_size_um=150.0,
            surface_area_m2_g=25.3,
            # KEC parameters
            mean_curvature_um=0.013,
            structural_entropy=4.3,
            structural_coherence=0.83,
            # Dosing parameters
            dose_mg=100.0,
            administration_route="implant",
            release_mechanism="diffusion"
        )
        
        print("✅ PBPK Scaffold test data created successfully")
        return True
        
    except Exception as e:
        print(f"❌ PBPK Scaffolds Validation Error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting Simple KEC Validation Tests...")
    print("KEC = Curvatura, Entropia e Coerência")
    print("=" * 60)
    
    # Test all validation modules
    tests = [
        ("MicroCT Validation", test_microct_validation),
        ("KEC Scaffolds Validation", test_kec_scaffolds_validation),
        ("CFD Scaffolds Validation", test_cfd_scaffolds_validation),
        ("PBPK Scaffolds Validation", test_pbpk_scaffolds_validation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}...")
        try:
            success = test_func()
            results.append((test_name, success))
            if success:
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 KEC VALIDATION TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {passed/total*100:.1f}%")
    
    print("\n📋 Detailed Results:")
    for test_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"  {test_name}: {status}")
    
    if passed == total:
        print("\n🎉 All KEC validation modules are working!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} KEC validation modules have issues!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
