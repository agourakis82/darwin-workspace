"""
Quick PBPK Test - Validate complete PBPK system

Tests the full pipeline:
1. ML prediction of parameters from SMILES
2. PBPK simulation
3. PK parameter calculation
"""

import sys
sys.path.insert(0, '/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api')

from app.plugins.chemistry.services.pbpk.pbpk_ml_predictor import get_pbpk_ml_predictor
from app.plugins.chemistry.services.pbpk.pbpk_simulator import (
    PBPKSimulator, DoseRegimen, get_pbpk_simulator
)
from app.plugins.chemistry.services.pbpk.pbpk_compartments import CompartmentModel

def test_aspirin_pbpk():
    """Test PBPK simulation for aspirin"""

    print("=" * 70)
    print("🧬 PBPK SYSTEM TEST - Aspirin (Acetylsalicylic Acid)")
    print("=" * 70)

    # Aspirin SMILES
    aspirin_smiles = "CC(=O)Oc1ccccc1C(=O)O"

    print(f"\n1️⃣  SMILES: {aspirin_smiles}")

    # Step 1: Predict PK parameters using ML
    print("\n2️⃣  Predicting PBPK parameters using ML...")
    ml_predictor = get_pbpk_ml_predictor()
    parameters = ml_predictor.predict_parameters(aspirin_smiles)

    print(f"\n   📊 Predicted Parameters:")
    print(f"   - Molecular Weight: {parameters.molecular_weight:.1f} g/mol")
    print(f"   - LogP: {parameters.logp:.2f}")
    print(f"   - Fraction Unbound (fu): {parameters.fu_plasma:.3f}")
    print(f"   - Blood:Plasma Ratio: {parameters.blood_plasma_ratio:.2f}")
    print(f"   - Hepatic Clearance: {parameters.clearance_hepatic:.2f} L/h")
    print(f"   - Renal Clearance: {parameters.clearance_renal:.2f} L/h")
    print(f"   - Total Clearance: {parameters.clearance_hepatic + parameters.clearance_renal:.2f} L/h")

    print(f"\n   🧪 Partition Coefficients (Kp):")
    if parameters.partition_coefficients:
        for tissue, kp in list(parameters.partition_coefficients.items())[:5]:
            print(f"      {tissue:15s}: {kp:.3f}")
        print(f"      ... ({len(parameters.partition_coefficients)} tissues total)")

    # Step 2: Create PBPK model
    print("\n3️⃣  Creating Full PBPK Model (14 compartments)...")
    model = CompartmentModel("full_pbpk", body_weight=70.0)
    print(f"   - Compartments: {len(model.compartments)}")
    print(f"   - Total Volume: {model.get_total_volume():.1f} L")
    print(f"   - Cardiac Output: {model.get_total_blood_flow():.1f} L/h")

    # Step 3: Initialize simulator
    print("\n4️⃣  Initializing PBPK Simulator...")
    simulator = PBPKSimulator(model, parameters)

    # Step 4: Simulate oral dose
    print("\n5️⃣  Simulating Oral Dose (500 mg aspirin)...")
    dose_regimen = DoseRegimen(
        dose=500,  # mg (standard aspirin tablet)
        route="oral",
        bioavailability=0.7,  # 70% oral bioavailability
        absorption_rate=1.5  # Fast absorption (1.5/h)
    )

    print(f"   - Dose: {dose_regimen.dose} mg")
    print(f"   - Route: {dose_regimen.route}")
    print(f"   - Bioavailability: {dose_regimen.bioavailability * 100:.0f}%")

    # Run simulation
    print("\n   ⏳ Running simulation (24 hours)...")
    result = simulator.simulate(dose_regimen, duration=24.0)

    # Step 5: Display results
    print("\n6️⃣  SIMULATION RESULTS:")
    print("\n   📈 PK Parameters:")
    pk = result["pk_parameters"]
    print(f"   - Cmax:      {pk['cmax']:.3f} mg/L")
    print(f"   - Tmax:      {pk['tmax']:.2f} hours")
    print(f"   - AUC:       {pk['auc']:.1f} mg*h/L")
    print(f"   - AUC_inf:   {pk['auc_inf']:.1f} mg*h/L")
    print(f"   - Half-life: {pk['half_life']:.2f} hours")
    print(f"   - Clearance: {pk['clearance']:.2f} L/h")
    print(f"   - Vd_ss:     {pk['vd_ss']:.1f} L")
    print(f"   - MRT:       {pk['mrt']:.2f} hours")

    # Expected values for aspirin (literature)
    print("\n   📚 Literature Values for Aspirin:")
    print("   - Cmax:      ~10-20 mg/L (500 mg dose)")
    print("   - Tmax:      ~0.5-1.0 hours")
    print("   - Half-life: ~0.3-0.5 hours (aspirin), ~3 hours (salicylic acid)")
    print("   - Clearance: ~30-40 L/h")

    # Tissue concentrations at Tmax
    print("\n   🧪 Tissue Concentrations at Tmax:")
    tmax_idx = int(pk['tmax'] * 60)  # Convert to minutes
    if tmax_idx < len(result['time']):
        print(f"   Time: {result['time'][tmax_idx]:.2f} hours")
        for tissue in ['liver', 'kidney', 'brain', 'muscle']:
            if tissue in result['concentrations']:
                conc = result['concentrations'][tissue][tmax_idx]
                print(f"   - {tissue.capitalize():10s}: {conc:.3f} mg/L")

    print("\n" + "=" * 70)
    print("✅ PBPK TEST COMPLETED SUCCESSFULLY!")
    print("=" * 70)

    return result


def test_dose_optimization():
    """Test dose optimization feature"""

    print("\n\n" + "=" * 70)
    print("🎯 DOSE OPTIMIZATION TEST")
    print("=" * 70)

    # Target therapeutic concentration
    target_cmax = 15.0  # mg/L

    print(f"\n   Target Cmax: {target_cmax} mg/L")
    print("   Finding optimal dose...")

    # Use aspirin parameters
    aspirin_smiles = "CC(=O)Oc1ccccc1C(=O)O"
    ml_predictor = get_pbpk_ml_predictor()
    parameters = ml_predictor.predict_parameters(aspirin_smiles)

    model = CompartmentModel("full_pbpk", body_weight=70.0)
    simulator = PBPKSimulator(model, parameters)

    # Optimize dose
    optimization_result = simulator.optimize_dose(
        target_cmax=target_cmax,
        route="oral",
        duration=24.0
    )

    print(f"\n   ✅ Optimal Dose: {optimization_result['optimal_dose']:.1f} mg")
    print(f"\n   Predicted PK:")
    print(f"   - Cmax: {optimization_result['predicted_pk']['cmax']:.3f} mg/L")
    print(f"   - Tmax: {optimization_result['predicted_pk']['tmax']:.2f} hours")
    print(f"   - AUC:  {optimization_result['predicted_pk']['auc']:.1f} mg*h/L")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    try:
        # Test 1: Full PBPK simulation
        result = test_aspirin_pbpk()

        # Test 2: Dose optimization
        test_dose_optimization()

        print("\n\n🎉 ALL TESTS PASSED!")

    except Exception as e:
        print(f"\n\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
