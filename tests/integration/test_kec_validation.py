#!/usr/bin/env python3
"""
Test Script for KEC Validation Modules
Tests all KEC validation modules: MicroCT, Scaffolds, CFD, and PBPK

KEC = Curvatura, Entropia e Coerência
"""

import sys
import os
import json
from datetime import datetime

# Add the backend path to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'darwin', 'backend', 'kec_unified_api'))

def test_microct_validation():
    """Test MicroCT validation module"""
    print("🔬 Testing MicroCT Validation Module...")
    
    try:
        from app.validation.microct_validation import get_microct_validator, MicroCTData
        
        validator = get_microct_validator()
        
        # Create test data with KEC parameters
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
        
        # Validate complete analysis
        result = validator.validate_complete_analysis("pcl_scaffold_001", test_data)
        
        print(f"✅ MicroCT Validation Status: {result['overall_validation_status']}")
        print(f"✅ KEC Validation Status: {result['kec_validation_status']}")
        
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
        
        # Create test data with KEC parameters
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
            flexural_modulus_mpa=39.2,
            # Degradation Properties
            degradation_rate_percent_day=0.9,
            mass_loss_50_percent_days=175,
            molecular_weight_retention_percent=84.5,
            # Biocompatibility
            cell_viability_percent=91.8,
            cell_adhesion_percent=87.5,
            cell_proliferation_rate=1.42,
            inflammatory_response_score=2.3,
            # Permeability
            water_permeability_m_s=1.3e-6,
            oxygen_permeability_m_s=2.9e-7,
            nutrient_diffusion_coefficient_m2_s=1.6e-9,
            # Angiogenesis
            angiogenesis_score=6.9,
            vessel_density_percent=15.8,
            vessel_diameter_um=46.1
        )
        
        # Validate complete KEC scaffold analysis
        result = validator.validate_complete_kec_scaffold("pcl_kec_001", test_data)
        
        print(f"✅ KEC Scaffolds Validation Status: {result['overall_validation_status']}")
        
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
        
        # Create test data with CFD simulation results
        test_data = CFDSimulationData(
            simulation_id="PCL_CFD_001",
            scaffold_id="PCL_001",
            material_type="PCL",
            mesh_resolution=1000000,
            solver_type="OpenFOAM",
            turbulence_model="k-epsilon",
            fluid_density_kg_m3=1000.0,
            fluid_viscosity_pa_s=0.001,
            fluid_velocity_m_s=0.01,
            inlet_pressure_pa=1000.0,
            outlet_pressure_pa=0.0,
            pressure_drop_pa=1000.0,
            # Flow results
            average_velocity_m_s=0.0087,
            max_velocity_m_s=0.026,
            pressure_gradient_pa_m=5100.0,
            # Mass transport results
            diffusion_coefficient_m2_s=1.6e-9,
            mass_transfer_coefficient_m_s=2.9e-6,
            # Permeability results
            permeability_m2=1.3e-12,
            darcy_permeability_m2=1.2e-12,
            kozeny_carman_constant=5.1,
            # Tortuosity results
            tortuosity_factor=1.47,
            effective_diffusivity_m2_s=1.1e-9,
            # KEC correlation results
            curvature_flow_correlation=0.79,
            entropy_flow_correlation=0.83,
            coherence_flow_correlation=0.76,
            convergence_criteria=1e-6,
            mesh_quality_score=0.92
        )
        
        # Validate complete CFD simulation
        result = validator.validate_complete_cfd_simulation("pcl_cfd_001", test_data)
        
        print(f"✅ CFD Scaffolds Validation Status: {result['overall_validation_status']}")
        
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
        
        # Create test data with PBPK simulation results
        test_data = PBPKScaffoldData(
            simulation_id="PCL_Vancomycin_001",
            scaffold_id="PCL_001",
            drug_id="Vancomycin",
            material_type="PCL",
            drug_name="Vancomycin",
            molecular_weight_da=1449.3,
            log_p=-3.1,
            solubility_mg_ml=100.0,
            pka=2.8,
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
            release_mechanism="diffusion",
            # PBPK model parameters
            release_rate_constant_h=0.052,
            diffusion_coefficient_m2_s=1.6e-9,
            partition_coefficient=0.82,
            # Drug release results
            cumulative_release_percent=[5.5, 13.2, 24.1, 36.0, 46.5, 56.0, 64.2, 71.2, 77.8, 82.8, 87.0, 90.2, 92.5, 94.1, 95.3],
            release_time_h=[1, 2, 4, 8, 12, 24, 48, 72, 96, 120, 144, 168, 192, 216, 240],
            release_rate_mg_h=[5.5, 7.7, 10.9, 11.9, 10.5, 10.3, 8.2, 7.0, 6.6, 5.0, 4.2, 3.2, 2.3, 1.6, 1.2],
            # Drug distribution results
            drug_concentration_mg_g=[86.5, 79.8, 66.2, 53.1, 42.5, 33.2, 26.1, 20.5, 15.8, 12.2, 9.3, 7.1, 5.4, 4.1, 3.2],
            distribution_depth_mm=[0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5],
            distribution_time_h=[1, 2, 4, 8, 12, 24, 48, 72, 96, 120, 144, 168, 192, 216, 240],
            # Clearance results
            clearance_rate_ml_h=2.6,
            half_life_h=6.2,
            bioavailability_percent=86.0,
            # Drug-scaffold interaction results
            binding_affinity_m=1.1e-6,
            binding_capacity_mg_g=15.8,
            interaction_energy_kj_mol=-26.2,
            # KEC correlation results
            curvature_release_correlation=0.79,
            entropy_release_correlation=0.83,
            coherence_release_correlation=0.76,
            # Validation metrics
            model_fit_r2=0.93,
            aic_score=127.1,
            bic_score=140.5
        )
        
        # Validate complete PBPK scaffold analysis
        result = validator.validate_complete_pbpk_scaffold("pcl_vancomycin_001", test_data)
        
        print(f"✅ PBPK Scaffolds Validation Status: {result['overall_validation_status']}")
        
        return True
        
    except Exception as e:
        print(f"❌ PBPK Scaffolds Validation Error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting KEC Validation Tests...")
    print("KEC = Curvatura, Entropia e Coerência")
    print("=" * 60)
    
    start_time = datetime.now()
    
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
    end_time = datetime.now()
    duration = end_time - start_time
    
    print("\n" + "=" * 60)
    print("📊 KEC VALIDATION TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {passed/total*100:.1f}%")
    print(f"Duration: {duration.total_seconds():.2f} seconds")
    
    print("\n📋 Detailed Results:")
    for test_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"  {test_name}: {status}")
    
    if passed == total:
        print("\n🎉 All KEC validation tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} KEC validation tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
